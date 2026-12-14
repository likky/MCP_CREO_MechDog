// Result evidence survives a blocked Toolkit disconnect. Never terminate Creo.
#pragma once
#include "third_party/json.hpp"
#include <Windows.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <thread>

static bool publish_native_json(const std::wstring &file, const nlohmann::json &value) {
    const std::wstring temporary = file + L".tmp";
    const std::string serialized =
        value.dump(2, ' ', false, nlohmann::json::error_handler_t::replace);
    // BUG-289 (N4): Windows AV/indexer/poller can briefly hold a transient sharing lock
    // on native_owner.json or its .tmp sibling during MoveFileExW. Retry up to 5 times
    // with short exponential backoff before reporting a persistence failure.
    const DWORD backoffs_ms[5] = {20, 40, 80, 160, 320};
    for (int attempt = 0; attempt < 6; ++attempt) {
        std::ofstream output(temporary, std::ios::binary | std::ios::trunc);
        // BUG-142: Toolkit error text can carry non-UTF-8 bytes. The default handler
        // throws, which left a 0-byte native_result.json.tmp and no receipt at all;
        // replacing the offending bytes keeps the execution/rollback facts readable.
        output << serialized;
        output.flush();
        bool written = output.good();
        output.close();
        if (written && MoveFileExW(temporary.c_str(), file.c_str(),
                                   MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)) {
            return true;
        }
        if (attempt < 5)
            Sleep(backoffs_ms[attempt]);
    }
    return false;
}

template <typename Disconnect>
static int deliver_native_result(const std::wstring &job, nlohmann::json report, bool connected,
                                 Disconnect disconnect, DWORD disconnect_budget_ms = 20000) {
    report["native_pid"] = GetCurrentProcessId();
    report["delivery_complete"] = false;
    report["completion_stage"] = "before_disconnect";
    report["disconnect_code"] = nullptr;
    report["disconnect_budget_seconds"] = disconnect_budget_ms / 1000.0;
    const std::wstring checkpoint = job + L"\\native_checkpoint.json";
    if (!publish_native_json(checkpoint, report))
        return 32;
    if (connected) {
        // BUG-142 test hook: hold the real worker after the pre-disconnect
        // checkpoint and before ProEngineerDisconnect. Default-off, bounded, and
        // only used to exercise an interrupted disconnect on a live session.
        if (const char *delay = std::getenv("MECHDOG_TEST_DISCONNECT_DELAY_MS")) {
            int milliseconds = std::atoi(delay);
            if (milliseconds > 0) {
                if (milliseconds > 60000)
                    milliseconds = 60000;
                std::fprintf(stderr, "TEST_DISCONNECT_DELAY_MS=%d\n", milliseconds);
                std::fflush(stderr);
                std::this_thread::sleep_for(std::chrono::milliseconds(milliseconds));
            }
        }
        HANDLE done = CreateEventW(nullptr, TRUE, FALSE, nullptr);
        if (!done)
            return 32;
        // Toolkit stays on the calling thread. The watchdog only writes evidence
        // and exits this helper if the SDK's nominal 15 s limit fails to return.
        std::thread watchdog([=]() mutable {
            if (WaitForSingleObject(done, disconnect_budget_ms) == WAIT_TIMEOUT) {
                report["completion_stage"] = "disconnect_timeout";
                publish_native_json(checkpoint, report);
                ExitProcess(31);
            }
        });
        int code = disconnect();
        SetEvent(done);
        watchdog.join();
        CloseHandle(done);
        report["disconnect_code"] = code;
    }
    report["completion_stage"] = "result_delivery";
    report["delivery_complete"] = true;
    if (!publish_native_json(job + L"\\native_result.json", report))
        return 32;
    return report.value("success", false) ? 0 : 30;
}
