// generic_round.cpp - DEV-004 P3: one domain of the generic job.
// The split of generic.cpp; shared symbols live in generic_internal.h.
#include "pch.h"
#include "toolkit_raii.h"
#include "generic_api.h"
#include "shell_selectors.h"
#include "generic_internal.h"
#include "round_preview.h"

const char *round_surface_type_name(ProSrftype t) {
    switch (t) {
    case PRO_SRF_PLANE:
        return "plane";
    case PRO_SRF_CYL:
        return "cylinder";
    case PRO_SRF_CONE:
        return "cone";
    case PRO_SRF_TORUS:
        return "torus";
    case PRO_SRF_B_SPL:
        return "b_spline";
    case PRO_SRF_SPL:
        return "spline";
    case PRO_SRF_FIL:
        return "fillet";
    case PRO_SRF_RUL:
        return "ruled";
    case PRO_SRF_REV:
        return "revolved";
    case PRO_SRF_TABCYL:
        return "tabulated_cylinder";
    default:
        return "non_analytic";
    }
}

const char *round_feat_status_name(ProFeatStatus st) {
    switch (st) {
    case PRO_FEAT_ACTIVE:
        return "active";
    case PRO_FEAT_SUPPRESSED:
        return "suppressed";
    case PRO_FEAT_UNREGENERATED:
        return "unregenerated";
    case PRO_FEAT_INVALID:
        return "invalid";
    default:
        return "other";
    }
}

static bool eval_surface_normal_at_point(ProSurface srf, const double pt[3], double out_n[3]) {
    ProUvParam uv = {0.0, 0.0};
    if (ProSurfaceParamEval((ProSolid)board, srf, const_cast<double *>(pt), uv) != PRO_TK_NO_ERROR)
        return false;
    ProVector xyz = {}, d1[2] = {}, d2[3] = {}, n = {};
    if (ProSurfaceXyzdataEval(srf, uv, xyz, d1, d2, n) != PRO_TK_NO_ERROR)
        return false;
    const double len = std::sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
    if (len <= 1e-12)
        return false;
    out_n[0] = n[0] / len;
    out_n[1] = n[1] / len;
    out_n[2] = n[2] / len;
    return true;
}

// BUG-180: collect geometric diagnostics for referenced round/chamfer edges so
// single-edge and multi-edge failures expose adjacent surface types, dihedral
// angle, and vertex sliver/tangent neighbors instead of a bare regen status.
J diagnose_round_edges(const J &refs, double mm_scale, size_t max_edges) {
    struct EdgeSample {
        int id = -1;
        double len_mm = 0.0;
        double p0[3] = {};
        double p1[3] = {};
        double t0[3] = {};
        double t1[3] = {};
        bool has_ends = false;
    };
    std::vector<EdgeSample> all_edges;
    std::set<int> seen_edge_ids;
    struct CollectCtx {
        double scale;
        std::vector<EdgeSample> *edges;
        std::set<int> *seen;
        ProSurface current_srf = nullptr;
    } collect_ctx = {mm_scale, &all_edges, &seen_edge_ids, nullptr};
    ProSolidSurfaceVisit((ProSolid)board,
                         [](ProSurface srf, ProError, ProAppData data) -> ProError {
                             auto *ctx = (CollectCtx *)data;
                             ctx->current_srf = srf;
                             ProSurfaceContourVisit(
                                 srf,
                                 [](ProContour cntr, ProError, ProAppData d2) -> ProError {
                                     auto *ctx2 = (CollectCtx *)d2;
                                     ProContourEdgeVisit(
                                         ctx2->current_srf, cntr,
                                         [](ProEdge edge, ProError, ProAppData d3) -> ProError {
                                             auto *ctx = (CollectCtx *)d3;
                                             int eid = -1;
                                             if (ProEdgeIdGet(edge, &eid) != PRO_TK_NO_ERROR ||
                                                 !ctx->seen->insert(eid).second)
                                                 return PRO_TK_NO_ERROR;
                                             EdgeSample s;
                                             s.id = eid;
                                             double len = 0.0;
                                             if (ProEdgeLengthEval(edge, &len) == PRO_TK_NO_ERROR)
                                                 s.len_mm = len * ctx->scale;
                                             ProVector d1 = {}, d2v = {}, dir = {};
                                             if (ProEdgeXyzdataEval(edge, 0.0, s.p0, d1, d2v,
                                                                    s.t0) == PRO_TK_NO_ERROR &&
                                                 ProEdgeXyzdataEval(edge, 1.0, s.p1, d1, d2v,
                                                                    s.t1) == PRO_TK_NO_ERROR)
                                                 s.has_ends = true;
                                             ctx->edges->push_back(s);
                                             return PRO_TK_NO_ERROR;
                                         },
                                         nullptr, d2);
                                     return PRO_TK_NO_ERROR;
                                 },
                                 nullptr, data);
                             return PRO_TK_NO_ERROR;
                         },
                         nullptr, &collect_ctx);

    const double pi = 3.14159265358979323846;
    const double vtx_tol_native = mm_scale > 0.0 ? 0.05 / mm_scale : 0.05;
    auto vertex_info = [&](int self_id, const double pt[3], const double self_tan[3]) -> J {
        int adj_count = 0;
        double min_len = -1.0, min_non_tan_len = -1.0;
        J tangent_ids = J::array();
        const double st_len = std::sqrt(self_tan[0] * self_tan[0] + self_tan[1] * self_tan[1] +
                                        self_tan[2] * self_tan[2]);
        for (const auto &e : all_edges) {
            if (e.id == self_id || !e.has_ends)
                continue;
            const double d0 = std::sqrt((e.p0[0] - pt[0]) * (e.p0[0] - pt[0]) +
                                        (e.p0[1] - pt[1]) * (e.p0[1] - pt[1]) +
                                        (e.p0[2] - pt[2]) * (e.p0[2] - pt[2]));
            const double d1 = std::sqrt((e.p1[0] - pt[0]) * (e.p1[0] - pt[0]) +
                                        (e.p1[1] - pt[1]) * (e.p1[1] - pt[1]) +
                                        (e.p1[2] - pt[2]) * (e.p1[2] - pt[2]));
            if (d0 > vtx_tol_native && d1 > vtx_tol_native)
                continue;
            adj_count++;
            if (min_len < 0.0 || e.len_mm < min_len)
                min_len = e.len_mm;
            bool is_tan = false;
            const double *other_tan = (d0 <= d1) ? e.t0 : e.t1;
            const double ot_len =
                std::sqrt(other_tan[0] * other_tan[0] + other_tan[1] * other_tan[1] +
                          other_tan[2] * other_tan[2]);
            if (st_len > 1e-12 && ot_len > 1e-12) {
                double cos_a = std::fabs((self_tan[0] * other_tan[0] + self_tan[1] * other_tan[1] +
                                          self_tan[2] * other_tan[2]) /
                                         (st_len * ot_len));
                cos_a = std::min(1.0, std::max(0.0, cos_a));
                if (std::acos(cos_a) * 180.0 / pi <= 1.0) {
                    is_tan = true;
                    if (tangent_ids.size() < 8)
                        tangent_ids.push_back(e.id);
                }
            }
            if (!is_tan && (min_non_tan_len < 0.0 || e.len_mm < min_non_tan_len))
                min_non_tan_len = e.len_mm;
        }
        return {{"adjacent_edge_count", adj_count},
                {"min_adjacent_edge_mm", min_len >= 0.0 ? J(min_len) : J(nullptr)},
                {"min_non_tangent_adjacent_edge_mm",
                 min_non_tan_len >= 0.0 ? J(min_non_tan_len) : J(nullptr)},
                {"tangent_adjacent_edge_ids", tangent_ids}};
    };

    J diagnostics = J::array();
    const size_t limit = std::min<size_t>(refs.size(), max_edges);
    for (size_t i = 0; i < limit; ++i) {
        if (!refs[i].is_object() || !refs[i].contains("edge"))
            continue;
        try {
            ProSelection sel = resolve(refs[i].at("edge"));
            ProModelitem mi = {};
            ProError ic = ProSelectionModelitemGet(sel, &mi);
            ProSelectionFree(&sel);
            if (ic != PRO_TK_NO_ERROR || mi.type != PRO_EDGE)
                continue;
            ProEdge edge = nullptr;
            if (ProEdgeInit((ProSolid)board, mi.id, &edge) != PRO_TK_NO_ERROR)
                continue;
            J entry = {{"reference_index", (int)i}, {"edge_id", mi.id}};
            double len = 0.0;
            if (ProEdgeLengthEval(edge, &len) == PRO_TK_NO_ERROR)
                entry["length_mm"] = len * mm_scale;
            ProVector p0 = {}, p1 = {}, pm = {}, d1 = {}, d2 = {}, t0 = {}, t1 = {}, tm = {};
            const bool has_mid = ProEdgeXyzdataEval(edge, 0.5, pm, d1, d2, tm) == PRO_TK_NO_ERROR;
            if (ProEdgeXyzdataEval(edge, 0.0, p0, d1, d2, t0) == PRO_TK_NO_ERROR)
                entry["start_vertex"] = vertex_info(mi.id, p0, t0);
            if (ProEdgeXyzdataEval(edge, 1.0, p1, d1, d2, t1) == PRO_TK_NO_ERROR)
                entry["end_vertex"] = vertex_info(mi.id, p1, t1);
            ProEdge n1 = nullptr, n2 = nullptr;
            ProSurface s1 = nullptr, s2 = nullptr;
            if (ProEdgeNeighborsGet(edge, &n1, &n2, &s1, &s2) == PRO_TK_NO_ERROR) {
                J adj_surfs = J::array();
                double normals[2][3] = {};
                int normal_count = 0;
                ProSurface pair_s[2] = {s1, s2};
                for (int k = 0; k < 2; ++k) {
                    if (!pair_s[k])
                        continue;
                    int sid = -1;
                    ProSurfaceIdGet(pair_s[k], &sid);
                    ProSrftype stype = PRO_SRF_NONE;
                    ProSurfaceTypeGet(pair_s[k], &stype);
                    J srec = {{"id", sid},
                              {"type", (int)stype},
                              {"type_name", round_surface_type_name(stype)}};
                    double area = 0.0;
                    if (ProSurfaceAreaEval(pair_s[k], &area) == PRO_TK_NO_ERROR && area >= 0.0) {
                        const double area_mm2 = area * mm_scale * mm_scale;
                        srec["area_mm2"] = area_mm2;
                        const double radial_step_mm =
                            round_preview::compute_annular_step_width_mm(pair_s[k], edge, mm_scale);
                        if (radial_step_mm > 0.0) {
                            srec["radial_step_width_mm"] = radial_step_mm;
                            srec["approx_width_mm"] = radial_step_mm;
                        } else if (len > 0.0 && mm_scale > 0.0) {
                            const double edge_len_mm = len * mm_scale;
                            if (edge_len_mm > 1e-6)
                                srec["approx_width_mm"] = area_mm2 / edge_len_mm;
                        }
                    }
                    if (has_mid &&
                        eval_surface_normal_at_point(pair_s[k], pm, normals[normal_count])) {
                        srec["normal_at_midpoint"] =
                            J::array({normals[normal_count][0], normals[normal_count][1],
                                      normals[normal_count][2]});
                        normal_count++;
                    }
                    adj_surfs.push_back(std::move(srec));
                }
                entry["adjacent_surfaces"] = std::move(adj_surfs);
                if (normal_count == 2) {
                    double dot_n = std::max(-1.0, std::min(1.0, normals[0][0] * normals[1][0] +
                                                                    normals[0][1] * normals[1][1] +
                                                                    normals[0][2] * normals[1][2]));
                    double dih = std::acos(std::fabs(dot_n)) * 180.0 / pi;
                    entry["dihedral_angle_deg"] = dih;
                    round_preview::classify_edge_convexity(edge, s1, normals[0], normals[1], tm,
                                                           dih, entry, mm_scale);
                }
            }
            diagnostics.push_back(std::move(entry));
        } catch (...) {
        }
    }
    return diagnostics;
}

#include "round_per_edge.h"

J diagnose_full_round_reference(const J &ref_obj, double mm_scale) {
    return diagnose_full_round_reference_impl(
        ref_obj, mm_scale,
        [](const J &refs, double scale) { return diagnose_round_edges(refs, scale); },
        round_surface_type_name);
}

// BUG-179 / BUG-281 (P1-3): implementation lives in round_per_edge.h to keep TU under 2000 lines.
J collect_created_surface_metrics(ProFeature &f, double mm_scale, bool is_chamfer) {
    return collect_created_surface_metrics_impl(f, mm_scale, is_chamfer);
}

// FEAT-081: geometry-level G2 curvature verification across shared boundary
// edges between newly created G2 round surfaces and adjacent support surfaces.
static bool eval_normal_curvature_along_dir(ProSurface srf, const double pt[3],
                                            const double tangent_edge[3], double mm_scale,
                                            const double *ref_normal, double *out_normal,
                                            double *out_kappa_inv_mm) {
    ProUvParam uv = {0.0, 0.0};
    if (ProSurfaceParamEval((ProSolid)board, srf, const_cast<double *>(pt), uv) != PRO_TK_NO_ERROR)
        return false;
    ProVector xyz = {}, d1[2] = {}, d2[3] = {}, n = {};
    if (ProSurfaceXyzdataEval(srf, uv, xyz, d1, d2, n) != PRO_TK_NO_ERROR)
        return false;
    const double nlen = std::sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
    if (nlen <= 1e-12)
        return false;
    double un[3] = {n[0] / nlen, n[1] / nlen, n[2] / nlen};
    if (ref_normal) {
        double dn = un[0] * ref_normal[0] + un[1] * ref_normal[1] + un[2] * ref_normal[2];
        if (dn < 0.0) {
            un[0] = -un[0];
            un[1] = -un[1];
            un[2] = -un[2];
        }
    }
    out_normal[0] = un[0];
    out_normal[1] = un[1];
    out_normal[2] = un[2];

    // Cross-boundary tangent direction d = normalize(un x tangent_edge).
    double cross[3] = {un[1] * tangent_edge[2] - un[2] * tangent_edge[1],
                       un[2] * tangent_edge[0] - un[0] * tangent_edge[2],
                       un[0] * tangent_edge[1] - un[1] * tangent_edge[0]};
    const double clen = std::sqrt(cross[0] * cross[0] + cross[1] * cross[1] + cross[2] * cross[2]);
    if (clen <= 1e-12)
        return false;
    cross[0] /= clen;
    cross[1] /= clen;
    cross[2] /= clen;

    const auto dot3 = [](const double a[3], const double b[3]) {
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    };
    const double E = dot3(d1[0], d1[0]);
    const double F = dot3(d1[0], d1[1]);
    const double G = dot3(d1[1], d1[1]);
    const double det = E * G - F * F;
    if (std::fabs(det) <= 1e-18)
        return false;
    const double rhs_u = dot3(cross, d1[0]);
    const double rhs_v = dot3(cross, d1[1]);
    const double a = (G * rhs_u - F * rhs_v) / det;
    const double b = (E * rhs_v - F * rhs_u) / det;
    const double first_form = E * a * a + 2.0 * F * a * b + G * b * b;
    if (first_form <= 1e-18)
        return false;
    // ProSurfaceXyzdataEval deriv2[3]: [0]=r_uu, [1]=r_vv, [2]=r_uv
    const double L = dot3(d2[0], un);
    const double N = dot3(d2[1], un);
    const double M = dot3(d2[2], un);
    const double second_form = L * a * a + 2.0 * M * a * b + N * b * b;
    const double kappa_native = second_form / first_form;
    *out_kappa_inv_mm = kappa_native / mm_scale;
    return std::isfinite(*out_kappa_inv_mm);
}

J measure_g2_round_verification(ProFeature &f, double mm_scale) {
    J out = {{"requested_curvature_continuous", true},
             {"native_conic_type", nullptr},
             {"native_conic_value", nullptr},
             {"sampled_edges", 0},
             {"sampled_points", 0},
             {"max_tangent_angle_deg", nullptr},
             {"max_curvature_gap_inv_mm", nullptr},
             {"tolerance_inv_mm", 0.002},
             {"verdict", "unsupported"},
             {"reason", nullptr}};
    // Read back native conic type & value from feature tree.
    ProElement tree = nullptr;
    if (ProFeatureElemtreeExtract(&f, nullptr, PRO_FEAT_EXTRACT_NO_OPTS, &tree) ==
        PRO_TK_NO_ERROR) {
        struct ConicRead {
            bool has_type = false;
            int type_val = 0;
            bool has_val = false;
            double conic_val = 0.0;
        } cread;
        ProElemtreeElementVisit(
            tree, nullptr, nullptr,
            [](ProElement, ProElement elem, ProElempath, ProAppData data) -> ProError {
                auto *c = (ConicRead *)data;
                ProElemId id = (ProElemId)0;
                if (ProElementIdGet(elem, &id) != PRO_TK_NO_ERROR)
                    return PRO_TK_NO_ERROR;
                if ((int)id == PRO_E_RNDCH_CONIC_TYPE && !c->has_type) {
                    if (ProElementIntegerGet(elem, nullptr, &c->type_val) == PRO_TK_NO_ERROR)
                        c->has_type = true;
                } else if ((int)id == PRO_E_RNDCH_CONIC_VALUE && !c->has_val) {
                    if (ProElementDoubleGet(elem, nullptr, &c->conic_val) == PRO_TK_NO_ERROR)
                        c->has_val = true;
                }
                return PRO_TK_NO_ERROR;
            },
            &cread);
        ProFeatureElemtreeFree(&f, tree);
        if (cread.has_type)
            out["native_conic_type"] = cread.type_val;
        if (cread.has_val)
            out["native_conic_value"] = cread.conic_val;
    }

    if (mm_scale <= 0.0) {
        out["reason"] = "unknown_length_unit_scale";
        return out;
    }
    J srf_ids_json = J::array();
    if (ProFeatureGeomitemVisit(&f, PRO_SURFACE, collect_geom_ids, nullptr, &srf_ids_json) !=
            PRO_TK_NO_ERROR ||
        srf_ids_json.empty()) {
        out["reason"] = "no_round_surfaces_found";
        return out;
    }
    std::set<int> round_srf_ids;
    for (const auto &v : srf_ids_json) {
        if (v.is_number_integer())
            round_srf_ids.insert(v.get<int>());
        else if (v.is_object() && v.contains("id") && v["id"].is_number_integer())
            round_srf_ids.insert(v["id"].get<int>());
    }

    const double pi = 3.14159265358979323846;
    struct G2Ctx {
        const std::set<int> *round_ids;
        double mm_scale;
        double pi;
        std::set<int> seen_edges;
        int sampled_edges = 0;
        int sampled_points = 0;
        double max_tan_deg = 0.0;
        double max_curv_gap = 0.0;
        ProSurface current_srf = nullptr;
    } g2ctx = {&round_srf_ids, mm_scale, pi, {}, 0, 0, 0.0, 0.0, nullptr};

    for (int sid : round_srf_ids) {
        ProSurface rsrf = nullptr;
        if (ProSurfaceInit((ProSolid)board, sid, &rsrf) != PRO_TK_NO_ERROR)
            continue;
        g2ctx.current_srf = rsrf;
        ProSurfaceContourVisit(
            rsrf,
            [](ProContour cntr, ProError, ProAppData d) -> ProError {
                auto *c0 = (G2Ctx *)d;
                ProContourEdgeVisit(
                    c0->current_srf, cntr,
                    [](ProEdge edge, ProError, ProAppData d2) -> ProError {
                        auto *c = (G2Ctx *)d2;
                        int eid = -1;
                        if (ProEdgeIdGet(edge, &eid) != PRO_TK_NO_ERROR ||
                            !c->seen_edges.insert(eid).second)
                            return PRO_TK_NO_ERROR;
                        ProEdge n1 = nullptr, n2 = nullptr;
                        ProSurface s1 = nullptr, s2 = nullptr;
                        if (ProEdgeNeighborsGet(edge, &n1, &n2, &s1, &s2) != PRO_TK_NO_ERROR ||
                            !s1 || !s2)
                            return PRO_TK_NO_ERROR;
                        int id1 = -1, id2 = -1;
                        ProSurfaceIdGet(s1, &id1);
                        ProSurfaceIdGet(s2, &id2);
                        const bool in1 = c->round_ids->count(id1) > 0;
                        const bool in2 = c->round_ids->count(id2) > 0;
                        if (in1 == in2)
                            return PRO_TK_NO_ERROR;
                        ProSurface rnd_s = in1 ? s1 : s2;
                        ProSurface adj_s = in1 ? s2 : s1;
                        int pts_on_edge = 0;
                        const double ts[3] = {0.25, 0.5, 0.75};
                        for (double t : ts) {
                            ProVector pt = {}, d1 = {}, d2v = {}, dir = {};
                            if (ProEdgeXyzdataEval(edge, t, pt, d1, d2v, dir) != PRO_TK_NO_ERROR)
                                continue;
                            double n_rnd[3] = {}, n_adj[3] = {};
                            double k_rnd = 0.0, k_adj = 0.0;
                            if (!eval_normal_curvature_along_dir(rnd_s, pt, dir, c->mm_scale,
                                                                 nullptr, n_rnd, &k_rnd))
                                continue;
                            if (!eval_normal_curvature_along_dir(adj_s, pt, dir, c->mm_scale, n_rnd,
                                                                 n_adj, &k_adj))
                                continue;
                            double cos_a = std::max(-1.0, std::min(1.0, n_rnd[0] * n_adj[0] +
                                                                            n_rnd[1] * n_adj[1] +
                                                                            n_rnd[2] * n_adj[2]));
                            double angle_deg = std::acos(cos_a) * 180.0 / c->pi;
                            // Skip sharp end-cap boundary edges (> 5 deg); only measure
                            // tangent seam edges where the G2 round blends into support faces.
                            if (angle_deg > 5.0)
                                continue;
                            double gap = std::fabs(k_rnd - k_adj);
                            if (angle_deg > c->max_tan_deg)
                                c->max_tan_deg = angle_deg;
                            if (gap > c->max_curv_gap)
                                c->max_curv_gap = gap;
                            pts_on_edge++;
                            c->sampled_points++;
                        }
                        if (pts_on_edge > 0)
                            c->sampled_edges++;
                        return PRO_TK_NO_ERROR;
                    },
                    nullptr, d);
                return PRO_TK_NO_ERROR;
            },
            nullptr, &g2ctx);
    }

    out["sampled_edges"] = g2ctx.sampled_edges;
    out["sampled_points"] = g2ctx.sampled_points;
    if (g2ctx.sampled_points == 0) {
        out["verdict"] = "unsupported";
        out["reason"] = "no_tangent_seam_samples_evaluated";
        return out;
    }
    out["max_tangent_angle_deg"] = g2ctx.max_tan_deg;
    out["max_curvature_gap_inv_mm"] = g2ctx.max_curv_gap;
    const double tol = 0.002;
    if (g2ctx.max_curv_gap <= tol && g2ctx.max_tan_deg <= 0.5) {
        out["verdict"] = "pass";
        out["reason"] = "seam_curvature_gap_within_tolerance";
    } else {
        out["verdict"] = "fail";
        out["reason"] = "seam_curvature_gap_exceeds_tolerance";
    }
    return out;
}
