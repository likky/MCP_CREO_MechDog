// display_freeze.h - RAII display freeze guard for batch feature execution.
//
// Suppresses intermediate Creo graphics window and model-tree redraws during
// multi-feature plan/IR execution via PRO_FEAT_CR_DO_NOT_DISPLAY (ProFeature.h),
// and guarantees a single ProTreetoolRefresh + ProWindowRepaint on scope exit
// (including exception / rollback paths) so the Creo UI never stays stale.
#pragma once

#include <ProFeature.h>
#include <ProMdl.h>
#include <ProWindows.h>

namespace mechdog {

inline int &display_freeze_depth() noexcept {
    static int depth = 0;
    return depth;
}

inline bool display_freeze_active() noexcept {
    return display_freeze_depth() > 0;
}

inline ProFeatureCreateOptions effective_default_create_opt() noexcept {
    return display_freeze_active() ? PRO_FEAT_CR_DO_NOT_DISPLAY : PRO_FEAT_CR_NO_OPTS;
}

class ScopedDisplayFreeze {
  public:
    explicit ScopedDisplayFreeze(ProMdl *target_model, bool enable = true) noexcept
        : target_model_(target_model), active_(false), repainted_(false) {
        if (enable) {
            ++display_freeze_depth();
            active_ = true;
        }
    }

    ~ScopedDisplayFreeze() noexcept {
        unfreeze();
    }

    ScopedDisplayFreeze(const ScopedDisplayFreeze &) = delete;
    ScopedDisplayFreeze &operator=(const ScopedDisplayFreeze &) = delete;

    void unfreeze() noexcept {
        if (!active_)
            return;
        active_ = false;
        if (display_freeze_depth() > 0)
            --display_freeze_depth();
        if (display_freeze_depth() == 0 && target_model_ != nullptr && *target_model_ != nullptr) {
            int win_id = -1;
            if (ProMdlWindowGet(*target_model_, &win_id) == PRO_TK_NO_ERROR && win_id >= 0) {
                ProTreetoolRefresh(*target_model_);
                if (ProWindowRepaint(win_id) == PRO_TK_NO_ERROR)
                    repainted_ = true;
            }
        }
    }

    bool active() const noexcept {
        return active_;
    }
    bool repainted() const noexcept {
        return repainted_;
    }

  private:
    ProMdl *target_model_;
    bool active_;
    bool repainted_;
};

} // namespace mechdog
