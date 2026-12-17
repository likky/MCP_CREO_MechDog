// toolkit_raii.h - deterministic RAII guards for Pro/TOOLKIT handles and arrays.
//
// DEV-133: Worker translation units allocate ProArray / ProSelection / ProElement
// (and ProElempath) buffers and then call CK(...) helpers that throw ProError.
// Manual frees placed after those calls were skipped on every exception or early
// return. These guards own the handle for the current scope and release it on the
// way out. Ownership that is deliberately handed to the Toolkit (a child element
// added to a tree, or a handle returned to a caller) must use release().
#pragma once

#include <ProToolkit.h>
#include <ProArray.h>
#include <ProElement.h>
#include <ProElempath.h>
#include <ProSelection.h>

#include <type_traits>
#include <utility>

namespace mechdog::raii {

template <typename T> class ProArrayHandle {
  public:
    ProArrayHandle() noexcept = default;
    explicit ProArrayHandle(T *initial) noexcept : value(initial) {
    }
    ~ProArrayHandle() {
        reset();
    }
    ProArrayHandle(const ProArrayHandle &) = delete;
    ProArrayHandle &operator=(const ProArrayHandle &) = delete;

    ProArrayHandle(ProArrayHandle &&other) noexcept : value(other.value) {
        other.value = nullptr;
    }
    ProArrayHandle &operator=(ProArrayHandle &&other) noexcept {
        if (this != &other) {
            reset();
            value = other.value;
            other.value = nullptr;
        }
        return *this;
    }

    // Allocate `count` elements of T. Any buffer already held is freed first.
    ProError allocate(int count, int realloc_flag = 1) noexcept {
        reset();
        ProError code = ProArrayAlloc(count, static_cast<int>(sizeof(T)), realloc_flag,
                                      reinterpret_cast<ProArray *>(&value));
        if (code != PRO_TK_NO_ERROR)
            value = nullptr;
        return code;
    }

    T *get() noexcept {
        return value;
    }
    const T *get() const noexcept {
        return value;
    }
    T *operator->() noexcept {
        return value;
    }
    T &operator[](int index) noexcept {
        return value[index];
    }
    const T &operator[](int index) const noexcept {
        return value[index];
    }
    explicit operator bool() const noexcept {
        return value != nullptr;
    }
    // Element count reported by the Toolkit; returns -1 when unavailable.
    int size() const noexcept {
        if (!value)
            return 0;
        int count = 0;
        if (ProArraySizeGet(reinterpret_cast<ProArray>(value), &count) != PRO_TK_NO_ERROR)
            return -1;
        return count;
    }

    // Hand the buffer to the Toolkit/caller; the guard no longer owns it.
    T *release() noexcept {
        T *released = value;
        value = nullptr;
        return released;
    }
    void reset() noexcept {
        (void)reset_with_code();
    }
    // Same as reset() but reports the Toolkit free code to receipts that expose it.
    ProError reset_with_code() noexcept {
        if (!value)
            return PRO_TK_NO_ERROR;
        ProError code = ProArrayFree(reinterpret_cast<ProArray *>(&value));
        value = nullptr;
        return code;
    }

    // Public so code that passes the raw ProArray member to the Toolkit keeps the
    // same spelling as the hand-written guards this header replaces.
    T *value = nullptr;
};

// FreeFn may accept either T* (ProSelectionFree/ProElementFree style) or T.
template <typename T, auto FreeFn> class ScopedHandle {
  public:
    ScopedHandle() noexcept = default;
    explicit ScopedHandle(T initial) noexcept : value(initial) {
    }
    ~ScopedHandle() {
        reset();
    }
    ScopedHandle(const ScopedHandle &) = delete;
    ScopedHandle &operator=(const ScopedHandle &) = delete;

    ScopedHandle(ScopedHandle &&other) noexcept : value(other.value) {
        other.value = nullptr;
    }
    ScopedHandle &operator=(ScopedHandle &&other) noexcept {
        if (this != &other) {
            reset();
            value = other.value;
            other.value = nullptr;
        }
        return *this;
    }

    T get() const noexcept {
        return value;
    }
    T *out() noexcept {
        return &value;
    }
    explicit operator bool() const noexcept {
        return value != nullptr;
    }

    T release() noexcept {
        T released = value;
        value = nullptr;
        return released;
    }
    void reset() noexcept {
        if (value) {
            if constexpr (std::is_invocable_v<decltype(FreeFn), T *>)
                FreeFn(&value);
            else
                FreeFn(value);
            value = nullptr;
        }
    }

    T value = nullptr;
};

using ProSelectionHandle = ScopedHandle<ProSelection, ProSelectionFree>;
using ProElementHandle = ScopedHandle<ProElement, ProElementFree>;
using ProElempathHandle = ScopedHandle<ProElempath, ProElempathFree>;

} // namespace mechdog::raii
