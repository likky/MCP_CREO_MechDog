// DEV-133 offline check of the shared Toolkit RAII guards.
//
// Real SDK declarations, substituted Toolkit allocation/free calls. The guards
// only need the allocation and free functions, so no Toolkit library is linked,
// no Creo session is touched and no geometry is created.
#include "toolkit_raii.h"

#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>

namespace {

int array_allocs = 0, array_frees = 0;
int selection_allocs = 0, selection_frees = 0;
int element_allocs = 0, element_frees = 0;
int elempath_allocs = 0, elempath_frees = 0;
std::unordered_map<void *, int> array_sizes;

void reset_counters() {
    array_allocs = array_frees = 0;
    selection_allocs = selection_frees = 0;
    element_allocs = element_frees = 0;
    elempath_allocs = elempath_frees = 0;
    array_sizes.clear();
}

void throw_from_inside_scope() {
    mechdog::raii::ProArrayHandle<int> values;
    assert(values.allocate(4) == PRO_TK_NO_ERROR);
    throw 7;
}

} // namespace

ProError ProArrayAlloc(int n_objs, int obj_size, int, ProArray *p_array) {
    ++array_allocs;
    void *memory =
        std::calloc(static_cast<std::size_t>(n_objs), static_cast<std::size_t>(obj_size));
    if (!memory)
        return PRO_TK_OUT_OF_MEMORY;
    array_sizes[memory] = n_objs;
    *p_array = memory;
    return PRO_TK_NO_ERROR;
}

ProError ProArrayFree(ProArray *p_array) {
    ++array_frees;
    array_sizes.erase(*p_array);
    std::free(*p_array);
    *p_array = nullptr;
    return PRO_TK_NO_ERROR;
}

ProError ProArraySizeGet(ProArray array, int *p_size) {
    auto found = array_sizes.find(array);
    if (found == array_sizes.end())
        return PRO_TK_BAD_INPUTS;
    *p_size = found->second;
    return PRO_TK_NO_ERROR;
}

ProError ProSelectionAlloc(ProAsmcomppath *, ProModelitem *, ProSelection *p_selection) {
    ++selection_allocs;
    *p_selection =
        reinterpret_cast<ProSelection>(static_cast<std::uintptr_t>(0x1000) + selection_allocs);
    return PRO_TK_NO_ERROR;
}

ProError ProSelectionFree(ProSelection *p_selection) {
    ++selection_frees;
    *p_selection = nullptr;
    return PRO_TK_NO_ERROR;
}

ProError ProElementAlloc(ProElemId, ProElement *p_elem) {
    ++element_allocs;
    *p_elem = reinterpret_cast<ProElement>(static_cast<std::uintptr_t>(0x2000) + element_allocs);
    return PRO_TK_NO_ERROR;
}

ProError ProElementFree(ProElement *p_elem) {
    ++element_frees;
    *p_elem = nullptr;
    return PRO_TK_NO_ERROR;
}

ProError ProElempathAlloc(ProElempath *p_elem_path) {
    ++elempath_allocs;
    *p_elem_path =
        reinterpret_cast<ProElempath>(static_cast<std::uintptr_t>(0x3000) + elempath_allocs);
    return PRO_TK_NO_ERROR;
}

ProError ProElempathFree(ProElempath *p_elem_path) {
    ++elempath_frees;
    *p_elem_path = nullptr;
    return PRO_TK_NO_ERROR;
}

int main() {
    using namespace mechdog::raii;

    // 1. Scope owns an array: allocate, read/write, free exactly once at exit.
    reset_counters();
    {
        ProArrayHandle<int> values;
        assert(values.allocate(3) == PRO_TK_NO_ERROR);
        assert(values && values.size() == 3);
        values[0] = 10;
        values[1] = 20;
        values[2] = 30;
        assert(values[0] + values[1] + values[2] == 60);
        assert(array_allocs == 1 && array_frees == 0);
    }
    assert(array_frees == 1);

    // 2. Empty guards and repeated reset never call a free function.
    reset_counters();
    {
        ProArrayHandle<int> empty;
        assert(!empty && empty.size() == 0);
        empty.reset();
        ProSelectionHandle no_selection;
        no_selection.reset();
        ProElementHandle no_element;
        ProElempathHandle no_path;
    }
    assert(array_frees == 0 && selection_frees == 0 && element_frees == 0 && elempath_frees == 0);

    // 3. Re-allocating releases the previous buffer first (no leak, no double free).
    reset_counters();
    {
        ProArrayHandle<int> values;
        assert(values.allocate(2) == PRO_TK_NO_ERROR);
        assert(values.allocate(5) == PRO_TK_NO_ERROR);
        assert(array_allocs == 2 && array_frees == 1);
        assert(values.size() == 5);
    }
    assert(array_frees == 2);

    // 4. Early return from a scope still frees the array.
    reset_counters();
    {
        ProArrayHandle<int> values;
        assert(values.allocate(1) == PRO_TK_NO_ERROR);
        if (values)
            goto early_exit;
    }
early_exit:
    assert(array_frees == array_allocs);

    // 5. An exception thrown after allocation still frees the array.
    reset_counters();
    try {
        throw_from_inside_scope();
        assert(false);
    } catch (int) {
    }
    assert(array_allocs == 1 && array_frees == 1);

    // 6. release() transfers ownership: the guard no longer frees on exit.
    reset_counters();
    {
        ProArrayHandle<int> values;
        assert(values.allocate(2) == PRO_TK_NO_ERROR);
        int *released = values.release();
        assert(released != nullptr && !values);
        ProArray array = released;
        assert(ProArrayFree(&array) == PRO_TK_NO_ERROR);
    }
    assert(array_frees == 1);

    // 7. Move construction and move assignment keep exactly one owner.
    reset_counters();
    {
        ProArrayHandle<int> first;
        assert(first.allocate(2) == PRO_TK_NO_ERROR);
        ProArrayHandle<int> moved(std::move(first));
        assert(!first && moved && array_frees == 0);
        ProSelectionHandle one;
        assert(ProSelectionAlloc(nullptr, nullptr, one.out()) == PRO_TK_NO_ERROR);
        ProSelectionHandle two;
        two = std::move(one);
        assert(!one && two && selection_frees == 0);
    }
    assert(array_frees == 1 && selection_frees == 1);

    // 8. Selection, element and elempath guards free once; release skips the free.
    reset_counters();
    {
        ProSelectionHandle selection;
        assert(ProSelectionAlloc(nullptr, nullptr, selection.out()) == PRO_TK_NO_ERROR);
        ProElementHandle element;
        assert(ProElementAlloc(static_cast<ProElemId>(0), element.out()) == PRO_TK_NO_ERROR);
        ProElempathHandle path;
        assert(ProElempathAlloc(path.out()) == PRO_TK_NO_ERROR);
        ProSelectionHandle returned;
        assert(ProSelectionAlloc(nullptr, nullptr, returned.out()) == PRO_TK_NO_ERROR);
        assert(returned.release() != nullptr);
        assert(selection_frees == 0 && element_frees == 0 && elempath_frees == 0);
    }
    assert(selection_frees == 1 && element_frees == 1 && elempath_frees == 1);
    assert(selection_allocs == 2);

    std::printf("toolkit_raii_ok\n");
    return 0;
}
