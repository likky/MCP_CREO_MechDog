// generic_solid.cpp - DEV-004 P3: one domain of the generic job.
// The split of generic.cpp; shared symbols live in generic_internal.h.
#include "pch.h"
#include "display_freeze.h"
#include "toolkit_raii.h"
#include "generic_api.h"
#include "generic_internal.h"

// BUG-272: snapshot non-centerline entities before inserting a sketch_points
// revolve axis so we can verify zero profile distortion before committing any
// redefine().
struct SketchEntitySnapshot {
    int id = -1;
    int type = 0;
    double p0[2] = {0.0, 0.0};
    double p1[2] = {0.0, 0.0};
    double center[2] = {0.0, 0.0};
    double radius = 0.0;
    double start_angle = 0.0;
    double end_angle = 0.0;
};

static std::vector<SketchEntitySnapshot> snapshot_non_centerline_entities(ProSection section) {
    std::vector<SketchEntitySnapshot> out;
    ProIntlist ids = nullptr;
    int count = 0;
    if (ProSectionEntityIdsGet(section, &ids, &count) != PRO_TK_NO_ERROR || !ids || count <= 0)
        return out;
    for (int i = 0; i < count; ++i) {
        Pro2dEntdef *def = nullptr;
        if (ProSectionEntityGet(section, ids[i], &def) != PRO_TK_NO_ERROR || !def)
            continue;
        if (def->type == PRO_2D_CENTER_LINE || def->type == PRO_2D_CONSTR_CIRCLE)
            continue;
        SketchEntitySnapshot snap;
        snap.id = ids[i];
        snap.type = (int)def->type;
        if (def->type == PRO_2D_LINE) {
            auto *l = (Pro2dLinedef *)def;
            snap.p0[0] = l->end1[0];
            snap.p0[1] = l->end1[1];
            snap.p1[0] = l->end2[0];
            snap.p1[1] = l->end2[1];
            out.push_back(snap);
        } else if (def->type == PRO_2D_ARC) {
            auto *a = (Pro2dArcdef *)def;
            snap.center[0] = a->center[0];
            snap.center[1] = a->center[1];
            snap.radius = a->radius;
            snap.start_angle = a->start_angle;
            snap.end_angle = a->end_angle;
            snap.p0[0] = a->center[0] + a->radius * cos(a->start_angle);
            snap.p0[1] = a->center[1] + a->radius * sin(a->start_angle);
            snap.p1[0] = a->center[0] + a->radius * cos(a->end_angle);
            snap.p1[1] = a->center[1] + a->radius * sin(a->end_angle);
            out.push_back(snap);
        } else if (def->type == PRO_2D_CIRCLE) {
            auto *c = (Pro2dCircledef *)def;
            snap.center[0] = c->center[0];
            snap.center[1] = c->center[1];
            snap.radius = c->radius;
            out.push_back(snap);
        } else if (def->type == PRO_2D_POINT) {
            auto *p = (Pro2dPointdef *)def;
            snap.p0[0] = p->pnt[0];
            snap.p0[1] = p->pnt[1];
            out.push_back(snap);
        }
    }
    ProArrayFree((ProArray *)&ids);
    return out;
}

static double max_snapshot_drift_mm(ProSection section,
                                    const std::vector<SketchEntitySnapshot> &before,
                                    int &worst_entity_id) {
    double max_drift = 0.0;
    worst_entity_id = -1;
    auto update = [&](double d, int id) {
        if (d > max_drift) {
            max_drift = d;
            worst_entity_id = id;
        }
    };
    for (const auto &snap : before) {
        Pro2dEntdef *def = nullptr;
        if (ProSectionEntityGet(section, snap.id, &def) != PRO_TK_NO_ERROR || !def) {
            update(1e9, snap.id);
            continue;
        }
        if (snap.type == PRO_2D_LINE && def->type == PRO_2D_LINE) {
            auto *l = (Pro2dLinedef *)def;
            double d0 = hypot(l->end1[0] - snap.p0[0], l->end1[1] - snap.p0[1]);
            double d1 = hypot(l->end2[0] - snap.p1[0], l->end2[1] - snap.p1[1]);
            double d0_sw = hypot(l->end1[0] - snap.p1[0], l->end1[1] - snap.p1[1]);
            double d1_sw = hypot(l->end2[0] - snap.p0[0], l->end2[1] - snap.p0[1]);
            update(std::min(std::max(d0, d1), std::max(d0_sw, d1_sw)), snap.id);
        } else if (snap.type == PRO_2D_ARC && def->type == PRO_2D_ARC) {
            auto *a = (Pro2dArcdef *)def;
            double dc = hypot(a->center[0] - snap.center[0], a->center[1] - snap.center[1]);
            double dr = fabs(a->radius - snap.radius);
            double ax0 = a->center[0] + a->radius * cos(a->start_angle);
            double ay0 = a->center[1] + a->radius * sin(a->start_angle);
            double ax1 = a->center[0] + a->radius * cos(a->end_angle);
            double ay1 = a->center[1] + a->radius * sin(a->end_angle);
            double dp = std::min(std::max(hypot(ax0 - snap.p0[0], ay0 - snap.p0[1]),
                                          hypot(ax1 - snap.p1[0], ay1 - snap.p1[1])),
                                 std::max(hypot(ax0 - snap.p1[0], ay0 - snap.p1[1]),
                                          hypot(ax1 - snap.p0[0], ay1 - snap.p0[1])));
            update(std::max({dc, dr, dp}), snap.id);
        } else if (snap.type == PRO_2D_CIRCLE && def->type == PRO_2D_CIRCLE) {
            auto *c = (Pro2dCircledef *)def;
            double dc = hypot(c->center[0] - snap.center[0], c->center[1] - snap.center[1]);
            double dr = fabs(c->radius - snap.radius);
            update(std::max(dc, dr), snap.id);
        } else if (snap.type == PRO_2D_POINT && def->type == PRO_2D_POINT) {
            auto *p = (Pro2dPointdef *)def;
            update(hypot(p->pnt[0] - snap.p0[0], p->pnt[1] - snap.p0[1]), snap.id);
        }
    }
    return max_drift;
}

// DEV-100 (§8) / BUG-272: ensure the target sketch carries a construction
// centerline collinear with axis={kind:"sketch_points",start_mm,end_mm} without
// distorting existing solid profile geometry. Returns measured max entity drift
// in mm (0.0 when reused).
double ensure_revolve_sketch_centerline(const J &op, ProFeature &sketch_f) {
    if (!op.contains("axis") || !op["axis"].is_object() ||
        op["axis"].value("kind", "") != "sketch_points")
        return 0.0;
    const J *meta =
        op["sketch"].is_string() ? alias_entry(op["sketch"].get<std::string>()) : nullptr;
    if (!meta || !meta->contains("origin") || !meta->contains("u_axis") ||
        !meta->contains("v_axis"))
        throw std::runtime_error(
            "Revolve axis kind 'sketch_points' requires a sketch label with stored frame metadata; "
            "pass a sketch label or use an explicit datum_axis_feature");
    ProElement root = nullptr;
    CK(ProFeatureElemtreeExtract(&sketch_f, nullptr, PRO_FEAT_EXTRACT_NO_OPTS, &root));
    try {
        J saved_path = meta->value("section_path", J::array({PRO_E_STD_SECTION, PRO_E_SKETCHER}));
        ProElement sk = get_path(root, saved_path);
        ProSection section = nullptr;
        CK(ProElementSpecialvalueGet(sk, nullptr, (ProAppData *)&section));
        CK(ProSectionIntentManagerModeSet(section, PRO_B_FALSE));
        ProMatrix loc;
        CK(ProSectionLocationGet(section, loc));
        V origin = vec((*meta)["origin"]);
        V u_axis = vec((*meta)["u_axis"]);
        V v_axis = vec((*meta)["v_axis"]);
        V normal = meta->contains("normal") ? vec((*meta)["normal"]) : V{0.0, 0.0, 1.0};
        bool loc_is_identity = true;
        for (int row = 0; row < 4 && loc_is_identity; row++)
            for (int col = 0; col < 4 && loc_is_identity; col++)
                if (fabs(loc[row][col] - (row == col ? 1.0 : 0.0)) > 1e-12)
                    loc_is_identity = false;
        const bool identity_plausible = fabs(normal[0]) < 1e-9 && fabs(normal[1]) < 1e-9 &&
                                        fabs(normal[2] - 1.0) < 1e-9 && fabs(origin[0]) < 1e-9 &&
                                        fabs(origin[1]) < 1e-9 && fabs(origin[2]) < 1e-9;
        const bool use_frame_basis = loc_is_identity && !identity_plausible;
        double target_pts[2][2];
        const J pt_specs[2] = {op["axis"]["start_mm"], op["axis"]["end_mm"]};
        for (int p_idx = 0; p_idx < 2; p_idx++) {
            double u_val = pt_specs[p_idx][0].get<double>();
            double v_val = pt_specs[p_idx][1].get<double>();
            if (use_frame_basis) {
                target_pts[p_idx][0] = u_val;
                target_pts[p_idx][1] = v_val;
            } else {
                V w = add(origin, add(scale(u_axis, u_val), scale(v_axis, v_val)));
                for (int i = 0; i < 2; i++)
                    target_pts[p_idx][i] = (w[0] - loc[3][0]) * loc[i][0] +
                                           (w[1] - loc[3][1]) * loc[i][1] +
                                           (w[2] - loc[3][2]) * loc[i][2];
            }
        }
        double tdx = target_pts[1][0] - target_pts[0][0];
        double tdy = target_pts[1][1] - target_pts[0][1];
        double tlen = hypot(tdx, tdy);
        if (tlen < 1e-9)
            throw std::runtime_error("Projected sketch_points revolve axis is degenerate");

        std::set<int> known_user_centerlines;
        if (meta->contains("entity_ids") && meta->contains("geometry")) {
            const J &record_ids = meta->at("entity_ids");
            for (const J &e : meta->at("geometry"))
                if (e.is_object() && e.value("type", "") == "centerline" && e.contains("name") &&
                    record_ids.contains(e.at("name").get<std::string>()))
                    known_user_centerlines.insert(
                        record_ids.at(e.at("name").get<std::string>()).get<int>());
        }
        if (meta->contains("revolve_centerline_id") &&
            meta->at("revolve_centerline_id").is_number_integer())
            known_user_centerlines.insert(meta->at("revolve_centerline_id").get<int>());

        int existing_centerlines = 0;
        bool collinear_found = false;
        for (int cl_ent_id : known_user_centerlines) {
            Pro2dEntdef *def = nullptr;
            if (ProSectionEntityGet(section, cl_ent_id, &def) != PRO_TK_NO_ERROR || !def)
                continue;
            if (def->type != PRO_2D_CENTER_LINE)
                continue;
            existing_centerlines++;
            auto *line = (Pro2dLinedef *)def;
            double d1 = fabs((line->end1[0] - target_pts[0][0]) * tdy -
                             (line->end1[1] - target_pts[0][1]) * tdx) /
                        tlen;
            double d2 = fabs((line->end2[0] - target_pts[0][0]) * tdy -
                             (line->end2[1] - target_pts[0][1]) * tdx) /
                        tlen;
            if (d1 <= 1e-6 && d2 <= 1e-6)
                collinear_found = true;
        }

        if (existing_centerlines == 1 && collinear_found) {
            log("REVOLVE_SKETCH_POINTS_CENTERLINE=reused\n");
            CK(ProFeatureElemtreeFree(&sketch_f, root));
            return 0.0;
        }
        if (existing_centerlines > 0)
            throw std::runtime_error(
                "Revolve sketch_points axis conflicts with an existing construction centerline "
                "in the sketch; omit axis to use the existing centerline or use an explicit "
                "datum_axis_feature");

        const auto before_entities = snapshot_non_centerline_entities(section);

        Pro2dLinedef cl = {};
        cl.type = PRO_2D_CENTER_LINE;
        cl.end1[0] = target_pts[0][0];
        cl.end1[1] = target_pts[0][1];
        cl.end2[0] = target_pts[1][0];
        cl.end2[1] = target_pts[1][1];
        int cl_id = -1;
        CK(ProSectionEntityAdd(section, (Pro2dEntdef *)&cl, &cl_id));

        // BUG-272: never run ProSectionAutodim on an already-solved sketch
        // (especially dimensioning="coordinates"), as autodim re-solves the
        // entire profile and can silently deform closed thin-wall contours.
        // Solve in coordinates mode (epsilon=1e-9, no autodim unless solve
        // fails), then strictly verify zero drift on every pre-existing
        // profile entity before redefining the sketch.
        CK(ProSectionEpsilonSet(section, 0.000000001));
        ProWSecerror sec_err = nullptr;
        CK(ProSecerrorAlloc(&sec_err));
        ProError direct_solve = ProSectionSolve(section, &sec_err);
        ProError direct_regen = direct_solve == PRO_TK_NO_ERROR
                                    ? ProSectionRegenerate(section, &sec_err)
                                    : direct_solve;
        ProSecerrorFree(&sec_err);
        if (direct_solve != PRO_TK_NO_ERROR || direct_regen != PRO_TK_NO_ERROR) {
            log("REVOLVE_SKETCH_POINTS_DIRECT_SOLVE=%d regen=%d; fallback=coordinates\n",
                (int)direct_solve, (int)direct_regen);
            solve_profile(section, J{{"dimensioning", "coordinates"}});
        }

        int worst_id = -1;
        const double max_drift_mm = max_snapshot_drift_mm(section, before_entities, worst_id);
        log("REVOLVE_SKETCH_POINTS_DRIFT max_mm=%.9g worst_entity_id=%d checked=%zu\n",
            max_drift_mm, worst_id, before_entities.size());
        constexpr double kMaxAllowedDriftMm = 1e-4;
        if (max_drift_mm > kMaxAllowedDriftMm) {
            char msg[512];
            std::snprintf(
                msg, sizeof(msg),
                "REVOLVE_SKETCH_POINTS_DISTORTED: inserting sketch_points revolve axis moved "
                "existing sketch entity id=%d by %.6f mm (limit %.6f mm); sketch was NOT modified. "
                "Define a {\"type\":\"centerline\",...} entity directly inside the sketch and omit "
                "axis, or pass an explicit datum_axis_feature.",
                worst_id, max_drift_mm, kMaxAllowedDriftMm);
            throw std::runtime_error(msg);
        }

        CK(ProElementSpecialvalueSet(sk, (ProAppData)section));
        redefine(&sketch_f, root);
        CK(ProFeatureElemtreeFree(&sketch_f, root));
        aliases[op["sketch"].get<std::string>()]["revolve_centerline_id"] = cl_id;
        log("REVOLVE_SKETCH_POINTS_CENTERLINE=added id=%d end1=%.9f,%.9f end2=%.9f,%.9f\n", cl_id,
            cl.end1[0], cl.end1[1], cl.end2[0], cl.end2[1]);
        return max_drift_mm;
    } catch (...) {
        ProFeatureElemtreeFree(&sketch_f, root);
        throw;
    }
}

// gap 5.8 (BUG-240): the material side along the sketch normal, measured from
// the regeneration outline in a frame whose third axis is that normal. Datums
// and curves are excluded so a datum plane's display extent is not mistaken for
// material. The outline is a box in the requested orientation, so the interval
// is conservative: it can be larger than the true swept material, but it never
// reports material on a side where the box has none.
bool material_interval_along_normal(const V &origin, const V &normal, double &lo, double &hi,
                                    ProError &code) {
    const double length = std::sqrt(dot(normal, normal));
    if (!std::isfinite(length) || length < 1e-12) {
        code = PRO_TK_BAD_INPUTS;
        return false;
    }
    const V n = scale(normal, 1.0 / length);
    const V helper = std::fabs(n[0]) < 0.9 ? V{1, 0, 0} : V{0, 1, 0};
    V u = cross(helper, n);
    const double u_length = std::sqrt(dot(u, u));
    if (!std::isfinite(u_length) || u_length < 1e-12) {
        code = PRO_TK_BAD_INPUTS;
        return false;
    }
    u = scale(u, 1.0 / u_length);
    const V v = cross(n, u);
    // BUG-287: ProSolidOutlineCompute transforms points as row vectors (p_out = p_in * frame),
    // so target axes (u, v, n) must occupy the COLUMNS of `frame` (p_out[2] = dot(p_in, n)).
    ProMatrix frame = {
        {u[0], v[0], n[0], 0}, {u[1], v[1], n[1], 0}, {u[2], v[2], n[2], 0}, {0, 0, 0, 1}};
    ProSolidOutlExclTypes excludes[] = {PRO_OUTL_EXC_DATUM_PLANE, PRO_OUTL_EXC_DATUM_POINT,
                                        PRO_OUTL_EXC_DATUM_CSYS, PRO_OUTL_EXC_DATUM_AXES,
                                        PRO_OUTL_EXC_ALL_CRVS};
    Pro3dPnt corners[2] = {};
    code = ProSolidOutlineCompute((ProSolid)board, frame, excludes, 5, corners);
    if (code != PRO_TK_NO_ERROR)
        return false;
    const double base = dot(origin, n);
    const double first = corners[0][2] - base, second = corners[1][2] - base;
    lo = std::min(first, second);
    hi = std::max(first, second);
    return true;
}
