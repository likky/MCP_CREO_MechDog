#pragma once
// BUG-279 (P1-2) & BUG-268: per-edge round classification, degenerate full-round
// pair detection, and full_round failure diagnostics extracted from generic_round.cpp
// to keep translation unit line counts under the native layout gate.

#include "generic_internal.h"
#include "round_preview.h"
#include "edge_tangent_chain.h"
#include <ProEdge.h>
#include <ProSurface.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <limits>
#include <set>
#include <string>
#include <vector>

struct DegenerateRoundPair {
    int a = -1;
    int b = -1;
    double distance_mm = 0.0;
    bool same_planar_face = false;
    int shared_surface_id = -1;
};

static bool check_same_planar_circular_pair(int id_a, int id_b, int &shared_sid_out) {
    shared_sid_out = -1;
    ProEdge ea = nullptr, eb = nullptr;
    if (ProEdgeInit((ProSolid)board, id_a, &ea) != PRO_TK_NO_ERROR ||
        ProEdgeInit((ProSolid)board, id_b, &eb) != PRO_TK_NO_ERROR)
        return false;
    auto is_arc_edge = [](ProEdge e) -> bool {
        ProGeomitemdata *data = nullptr;
        if (ProEdgeDataGet(e, &data) != PRO_TK_NO_ERROR || !data)
            return false;
        ProCurvedata *curve = data->data.p_curve_data;
        ProEnttype ct = PRO_ENT_NONE;
        const bool ok =
            curve && ProCurvedataTypeGet(curve, &ct) == PRO_TK_NO_ERROR && ct == PRO_ENT_ARC;
        ProGeomitemdataFree(&data);
        return ok;
    };
    if (!is_arc_edge(ea) && !is_arc_edge(eb))
        return false;
    ProEdge n1 = nullptr, n2 = nullptr;
    ProSurface sa1 = nullptr, sa2 = nullptr, sb1 = nullptr, sb2 = nullptr;
    if (ProEdgeNeighborsGet(ea, &n1, &n2, &sa1, &sa2) != PRO_TK_NO_ERROR ||
        ProEdgeNeighborsGet(eb, &n1, &n2, &sb1, &sb2) != PRO_TK_NO_ERROR)
        return false;
    ProSurface sa[2] = {sa1, sa2}, sb[2] = {sb1, sb2};
    for (int i = 0; i < 2; ++i) {
        if (!sa[i])
            continue;
        int ida = -1;
        if (ProSurfaceIdGet(sa[i], &ida) != PRO_TK_NO_ERROR || ida < 0)
            continue;
        ProSrftype st = PRO_SRF_NONE;
        if (ProSurfaceTypeGet(sa[i], &st) != PRO_TK_NO_ERROR || st != PRO_SRF_PLANE)
            continue;
        for (int j = 0; j < 2; ++j) {
            if (!sb[j])
                continue;
            int idb = -1;
            if (ProSurfaceIdGet(sb[j], &idb) == PRO_TK_NO_ERROR && idb == ida) {
                shared_sid_out = ida;
                return true;
            }
        }
    }
    return false;
}

static bool edge_ref_id(const J &ref, int &id) {
    if (!ref.is_object() || !ref.contains("edge"))
        return false;
    const J &edge = ref.at("edge");
    if (!edge.is_object() || !edge.contains("id") || !edge["id"].is_number_integer())
        return false;
    id = edge["id"].get<int>();
    return id >= 0;
}

static bool sample_edge_points(int edge_id, double mm_scale,
                               std::vector<std::array<double, 3>> &out) {
    ProEdge edge = nullptr;
    if (ProEdgeInit((ProSolid)board, edge_id, &edge) != PRO_TK_NO_ERROR || !edge)
        return false;
    for (int step = 0; step <= 8; ++step) {
        ProVector p = {}, d1 = {}, d2 = {}, dir = {};
        if (ProEdgeXyzdataEval(edge, step / 8.0, p, d1, d2, dir) != PRO_TK_NO_ERROR)
            return false;
        out.push_back({p[0] * mm_scale, p[1] * mm_scale, p[2] * mm_scale});
    }
    return true;
}

static std::vector<DegenerateRoundPair> find_all_degenerate_full_round_pairs(const J &refs,
                                                                             double size_mm,
                                                                             double mm_scale) {
    std::vector<DegenerateRoundPair> out;
    if (!(size_mm > 0.0))
        return out;
    std::vector<int> ids;
    for (const auto &ref : refs) {
        int id = -1;
        if (edge_ref_id(ref, id))
            ids.push_back(id);
    }
    if (ids.size() < 2)
        return out;
    std::vector<std::vector<std::array<double, 3>>> samples(ids.size());
    for (size_t i = 0; i < ids.size(); ++i)
        sample_edge_points(ids[i], mm_scale, samples[i]);
    const double target = 2.0 * size_mm;
    // BUG-335: only classify opposing twin edges as degenerate_full_round when 2*R actually
    // reaches/exceeds the edge separation (within 5 um), not when 2*R leaves a valid flat land
    // (e.g. R1.26 on a 2.54 mm plate has 0.02 mm land and must not be misclassified).
    const double tol_over = std::max(0.05, 0.02 * target);
    struct RankedPair {
        double miss;
        DegenerateRoundPair pair;
    };
    std::vector<RankedPair> ranked;
    for (size_t i = 0; i < ids.size(); ++i) {
        if (samples[i].empty())
            continue;
        for (size_t j = i + 1; j < ids.size(); ++j) {
            if (samples[j].empty())
                continue;
            double min_distance = std::numeric_limits<double>::infinity();
            for (const auto &pa : samples[i]) {
                for (const auto &pb : samples[j]) {
                    const double dx = pa[0] - pb[0], dy = pa[1] - pb[1], dz = pa[2] - pb[2];
                    min_distance = std::min(min_distance, std::sqrt(dx * dx + dy * dy + dz * dz));
                }
            }
            if (!std::isfinite(min_distance) || min_distance <= 1e-6)
                continue;
            const double gap = min_distance - target;
            if (gap <= 0.005 && gap >= -tol_over) {
                int shared_sid = -1;
                const bool same_plane = check_same_planar_circular_pair(ids[i], ids[j], shared_sid);
                ranked.push_back(
                    {std::fabs(gap), {ids[i], ids[j], min_distance, same_plane, shared_sid}});
            }
        }
    }
    std::sort(ranked.begin(), ranked.end(),
              [](const RankedPair &x, const RankedPair &y) { return x.miss < y.miss; });
    out.reserve(ranked.size());
    for (const auto &item : ranked)
        out.push_back(item.pair);
    return out;
}

static bool find_degenerate_full_round_pair(const J &refs, double size_mm, double mm_scale,
                                            DegenerateRoundPair &pair) {
    auto all = find_all_degenerate_full_round_pairs(refs, size_mm, mm_scale);
    if (all.empty())
        return false;
    pair = all.front();
    return true;
}

static J degenerate_pairs_json(const std::vector<DegenerateRoundPair> &pairs, size_t limit = 24) {
    J arr = J::array();
    for (size_t i = 0; i < pairs.size() && i < limit; ++i) {
        J item = {{"edge_id_1", pairs[i].a},
                  {"edge_id_2", pairs[i].b},
                  {"edge_distance_mm", pairs[i].distance_mm}};
        if (pairs[i].same_planar_face) {
            item["same_planar_face"] = true;
            item["shared_surface_id"] = pairs[i].shared_surface_id;
        }
        arr.push_back(std::move(item));
    }
    return arr;
}

static J degenerate_full_round_json(const std::vector<DegenerateRoundPair> &pairs, double req_size,
                                    const std::string &guidance = "") {
    const auto &deg = pairs.front();
    J out = {{"edge_id_1", deg.a},
             {"edge_id_2", deg.b},
             {"edge_distance_mm", deg.distance_mm},
             {"requested_size_mm", req_size},
             {"mutually_exclusive", true},
             {"twin_pair_count", (int)pairs.size()},
             {"pairs", degenerate_pairs_json(pairs)}};
    if (!guidance.empty())
        out["guidance"] = guidance;
    return out;
}

static std::string classify_skipped_edge_reason(int eid, double req_size, const J &edge_diags,
                                                const std::vector<DegenerateRoundPair> &deg_pairs) {
    if (eid >= 0) {
        for (const auto &deg : deg_pairs) {
            if (eid == deg.a || eid == deg.b)
                return "degenerate_full_round";
        }
    }
    if (edge_diags.is_array() && !edge_diags.empty()) {
        const J &ed = edge_diags[0];
        if (ed.contains("dihedral_angle_deg") && ed["dihedral_angle_deg"].is_number()) {
            double dih = ed["dihedral_angle_deg"].get<double>();
            if (dih < 1.0 || dih > 179.0)
                return "tangent_intersection";
        }
        double min_adj = -1.0;
        for (const char *vk : {"start_vertex", "end_vertex"}) {
            if (ed.contains(vk) && ed[vk].is_object() && ed[vk].contains("min_adjacent_edge_mm") &&
                ed[vk]["min_adjacent_edge_mm"].is_number()) {
                double v = ed[vk]["min_adjacent_edge_mm"].get<double>();
                if (min_adj < 0.0 || v < min_adj)
                    min_adj = v;
            }
        }
        if (req_size > 0.0 && min_adj > 0.0 && req_size >= min_adj)
            return "radius_too_large";
        std::string fc = "kernel_rejected";
        std::string gd;
        round_preview::classify_surface_width_oversize(ed, req_size, fc, gd);
        if (fc != "kernel_rejected")
            return fc;
    }
    return "kernel_rejected";
}

static std::string format_full_round_error_suffix(const J &fr);

template <typename DiagnoseEdgesFn, typename SurfTypeNameFn>
static J diagnose_full_round_reference_impl(const J &ref_obj, double mm_scale,
                                            DiagnoseEdgesFn &&diag_edges,
                                            SurfTypeNameFn &&surf_type_name) {
    J out = J::object();
    if (!ref_obj.is_object())
        return out;
    if (ref_obj.contains("edges") && ref_obj["edges"].is_array() && ref_obj["edges"].size() == 2) {
        out["input_form"] = "edge_pair";
        J syn = J::array({J{{"edge", ref_obj["edges"][0]}}, J{{"edge", ref_obj["edges"][1]}}});
        J ed = diag_edges(syn, mm_scale);
        if (!ed.empty())
            out["edge_diagnostics"] = ed;
        int id0 = -1, id1 = -1;
        if (ref_obj["edges"][0].is_object() && ref_obj["edges"][0].contains("id") &&
            ref_obj["edges"][0]["id"].is_number_integer())
            id0 = ref_obj["edges"][0]["id"].get<int>();
        if (ref_obj["edges"][1].is_object() && ref_obj["edges"][1].contains("id") &&
            ref_obj["edges"][1]["id"].is_number_integer())
            id1 = ref_obj["edges"][1]["id"].get<int>();
        if (id0 >= 0 && id1 >= 0) {
            out["edge_ids"] = J::array({id0, id1});
            std::vector<std::array<double, 3>> s0, s1;
            if (sample_edge_points(id0, mm_scale, s0) && sample_edge_points(id1, mm_scale, s1) &&
                !s0.empty() && !s1.empty()) {
                double dmin = std::numeric_limits<double>::infinity();
                double dmax = 0.0;
                for (const auto &pa : s0) {
                    double best_a = std::numeric_limits<double>::infinity();
                    for (const auto &pb : s1) {
                        const double dx = pa[0] - pb[0], dy = pa[1] - pb[1], dz = pa[2] - pb[2];
                        const double d = std::sqrt(dx * dx + dy * dy + dz * dz);
                        best_a = std::min(best_a, d);
                        dmin = std::min(dmin, d);
                    }
                    if (std::isfinite(best_a))
                        dmax = std::max(dmax, best_a);
                }
                if (std::isfinite(dmin))
                    out["edge_distance_min_mm"] = dmin;
                if (dmax > 0.0)
                    out["edge_distance_max_mm"] = dmax;
            }
        }
        if (ed.size() == 2 && ed[0].contains("adjacent_surfaces") &&
            ed[1].contains("adjacent_surfaces")) {
            std::set<int> s0_ids;
            for (const auto &sf : ed[0]["adjacent_surfaces"])
                if (sf.is_object() && sf.contains("id") && sf["id"].is_number_integer())
                    s0_ids.insert(sf["id"].get<int>());
            J shared = J::array();
            for (const auto &sf : ed[1]["adjacent_surfaces"])
                if (sf.is_object() && sf.contains("id") && sf["id"].is_number_integer() &&
                    s0_ids.count(sf["id"].get<int>()))
                    shared.push_back(sf["id"].get<int>());
            out["shared_surface_ids"] = shared;
        }
    } else if (ref_obj.contains("surfaces") && ref_obj["surfaces"].is_array() &&
               ref_obj["surfaces"].size() == 3) {
        out["input_form"] = "surface_triple";
        J sinfo = J::array();
        for (size_t k = 0; k < 3; ++k) {
            try {
                ProSelection sel = resolve(ref_obj["surfaces"][k]);
                ProModelitem mi = {};
                ProError ic = ProSelectionModelitemGet(sel, &mi);
                ProSelectionFree(&sel);
                if (ic != PRO_TK_NO_ERROR || mi.type != PRO_SURFACE)
                    continue;
                ProSurface surf = nullptr;
                if (ProSurfaceInit((ProSolid)board, mi.id, &surf) != PRO_TK_NO_ERROR)
                    continue;
                ProSrftype stype = PRO_SRF_NONE;
                ProSurfaceTypeGet(surf, &stype);
                J rec = {{"role",
                          k == 2 ? "replace_surface" : ("side_surface_" + std::to_string(k + 1))},
                         {"surface_id", mi.id},
                         {"type_name", surf_type_name(stype)}};
                double area = 0.0;
                if (ProSurfaceAreaEval(surf, &area) == PRO_TK_NO_ERROR && area >= 0.0)
                    rec["area_mm2"] = area * mm_scale * mm_scale;
                sinfo.push_back(std::move(rec));
            } catch (...) {
            }
        }
        out["surfaces"] = std::move(sinfo);
    }
    return out;
}

static std::string format_full_round_error_suffix(const J &fr) {
    std::string suffix = " (full_round, failed_reference_index=0";
    if (fr.contains("edge_ids") && fr["edge_ids"].is_array() && fr["edge_ids"].size() == 2) {
        suffix += ", edges=[" + std::to_string(fr["edge_ids"][0].get<int>()) + "," +
                  std::to_string(fr["edge_ids"][1].get<int>()) + "]";
    }
    if (fr.contains("edge_distance_min_mm") && fr["edge_distance_min_mm"].is_number()) {
        char dbuf[96];
        std::snprintf(dbuf, sizeof(dbuf), ", edge_distance_min_mm=%.4g",
                      fr["edge_distance_min_mm"].get<double>());
        suffix += dbuf;
    }
    if (fr.contains("edge_distance_max_mm") && fr["edge_distance_max_mm"].is_number()) {
        char dbuf[96];
        std::snprintf(dbuf, sizeof(dbuf), ", edge_distance_max_mm=%.4g",
                      fr["edge_distance_max_mm"].get<double>());
        suffix += dbuf;
    }
    if (fr.contains("shared_surface_ids") && fr["shared_surface_ids"].is_array()) {
        suffix += ", shared_surface_ids=" + fr["shared_surface_ids"].dump();
        if (fr["shared_surface_ids"].empty())
            suffix += " (the two edges do not share a common band surface; use the "
                      "3-surface form {surfaces:[side1,side2,band]} or verify both edges "
                      "bound the same end face)";
    }
    if (fr.contains("surfaces") && fr["surfaces"].is_array())
        suffix += ", surfaces=" + fr["surfaces"].dump();
    suffix += ")";
    return suffix;
}

static std::string degenerate_full_round_guidance(double size_mm, const DegenerateRoundPair &pair,
                                                  size_t total_pairs = 1) {
    char count_note[64] = {};
    if (total_pairs > 1)
        std::snprintf(count_note, sizeof(count_note), "; %zu opposing twin pairs found",
                      total_pairs);
    char buf[960];
    std::snprintf(
        buf, sizeof(buf),
        "edges %d and %d are %.4g mm apart, which is ~2*requested size (%.4g mm%s): these "
        "opposing twin edges consume the full local width (degenerate full round). "
        "For equal-radius opposing twin edges on an open end face, use surface_type='full_round' "
        "with references=[{\"edges\": [{\"kind\": \"edge\", \"id\": %d}, {\"kind\": \"edge\", "
        "\"id\": %d}]}] (or 3 surfaces [side1, side2, end_band]). For thin-plate perimeters "
        "with closed loops, split opposing edges by adjacent face into separate creo_round calls "
        "(or use reference_mode='sequential' with on_reference_failure='skip_failed'), "
        "or reduce size strictly below %.4g mm.",
        pair.a, pair.b, pair.distance_mm, size_mm, count_note, pair.a, pair.b,
        pair.distance_mm * 0.5);
    return buf;
}

// BUG-179 / BUG-281 (P1-3): measure actual created surface count, evaluated surface count,
// total area, and chamfered edge length directly from the created feature's owned surfaces.
static J collect_created_surface_metrics_impl(ProFeature &f, double mm_scale, bool is_chamfer) {
    J out = J::object();
    if (f.id <= 0 || mm_scale <= 0.0)
        return out;
    J srf_ids = J::array();
    if (ProFeatureGeomitemVisit(&f, PRO_SURFACE, collect_geom_ids, nullptr, &srf_ids) !=
        PRO_TK_NO_ERROR)
        return out;
    auto evaluate_surfaces = [&](int &out_count, int &out_evaluated, int &out_failed,
                                 double &out_area_mm2, double &out_chamfer_len_mm) {
        out_count = 0;
        out_evaluated = 0;
        out_failed = 0;
        out_area_mm2 = 0.0;
        out_chamfer_len_mm = 0.0;
        for (const auto &id_val : srf_ids) {
            int sid = -1;
            if (id_val.is_number_integer())
                sid = id_val.get<int>();
            else if (id_val.is_object() && id_val.contains("id") &&
                     id_val["id"].is_number_integer())
                sid = id_val["id"].get<int>();
            else
                continue;
            ProSurface srf = nullptr;
            if (ProSurfaceInit((ProSolid)board, sid, &srf) != PRO_TK_NO_ERROR)
                continue;
            out_count++;
            double area = 0.0;
            if (ProSurfaceAreaEval(srf, &area) == PRO_TK_NO_ERROR && std::isfinite(area) &&
                area >= 0.0) {
                out_area_mm2 += area * mm_scale * mm_scale;
                out_evaluated++;
            } else {
                out_failed++;
            }
            if (is_chamfer) {
                struct MaxEdgeCtx {
                    ProSurface srf = nullptr;
                    double max_len = 0.0;
                } mctx = {srf, 0.0};
                ProSurfaceContourVisit(
                    srf,
                    [](ProContour cntr, ProError, ProAppData d) -> ProError {
                        auto *c0 = (MaxEdgeCtx *)d;
                        ProContourEdgeVisit(
                            c0->srf, cntr,
                            [](ProEdge edge, ProError, ProAppData d2) -> ProError {
                                auto *c = (MaxEdgeCtx *)d2;
                                double len = 0.0;
                                if (ProEdgeLengthEval(edge, &len) == PRO_TK_NO_ERROR &&
                                    len > c->max_len)
                                    c->max_len = len;
                                return PRO_TK_NO_ERROR;
                            },
                            nullptr, d);
                        return PRO_TK_NO_ERROR;
                    },
                    nullptr, &mctx);
                out_chamfer_len_mm += mctx.max_len * mm_scale;
            }
        }
    };
    int count = 0, evaluated = 0, eval_failed = 0;
    double total_area_mm2 = 0.0;
    double total_chamfer_len_mm = 0.0;
    evaluate_surfaces(count, evaluated, eval_failed, total_area_mm2, total_chamfer_len_mm);
    if (count > 0 && evaluated == 0) {
        ProSolidRegenerate((ProSolid)board, PRO_REGEN_NO_FLAGS);
        evaluate_surfaces(count, evaluated, eval_failed, total_area_mm2, total_chamfer_len_mm);
    }
    out["created_surface_count"] = count;
    out["evaluated_surface_count"] = evaluated;
    if (count > 0 && evaluated == 0) {
        out["created_surface_area_mm2"] = nullptr;
        out["created_surface_area_note"] = "round surfaces merged into adjacent tangent faces or "
                                           "unavailable to ProSurfaceAreaEval";
    } else {
        out["created_surface_area_mm2"] = total_area_mm2;
    }
    if (eval_failed > 0)
        out["area_eval_failed_count"] = eval_failed;
    if (is_chamfer)
        out["chamfered_edge_length_mm"] = total_chamfer_len_mm;
    return out;
}

// FEAT-160 (N5): analytic dry-run precheck metrics for round/chamfer:
// - tangent_edge_ids (|dihedral - 180| < 2 deg; should be excluded)
// - estimated_material_delta_mm3 and suggested_expected_material_delta_mm3 band
// - half_thickness_warning + conflict-free twin-pair suggested_groups (A/B)
static J build_round_precheck_metrics(const J &edge_diags,
                                      const std::vector<DegenerateRoundPair> &deg_pairs,
                                      double req_size, bool is_chamfer) {
    J out = J::object();
    J tangent_ids = J::array();
    double non_tangent_len_mm = 0.0;
    double convex_len_mm = 0.0, concave_len_mm = 0.0, unknown_len_mm = 0.0;
    int convex_count = 0, concave_count = 0;
    std::vector<int> non_tangent_ids;
    for (const auto &entry : edge_diags) {
        if (!entry.is_object())
            continue;
        int eid = entry.value("edge_id", -1);
        double len = entry.value("length_mm", 0.0);
        bool is_tangent = false;
        if (entry.contains("dihedral_angle_deg") && entry["dihedral_angle_deg"].is_number()) {
            double dih = entry["dihedral_angle_deg"].get<double>();
            if (std::fabs(dih - 180.0) < 2.0)
                is_tangent = true;
        }
        if (is_tangent) {
            if (eid > 0)
                tangent_ids.push_back(eid);
        } else {
            const double pos_len = len > 0.0 ? len : 0.0;
            non_tangent_len_mm += pos_len;
            const std::string cvx = entry.value("edge_convexity", std::string("unknown"));
            if (cvx == "convex") {
                convex_len_mm += pos_len;
                convex_count++;
            } else if (cvx == "concave") {
                concave_len_mm += pos_len;
                concave_count++;
            } else {
                unknown_len_mm += pos_len;
            }
            if (eid > 0)
                non_tangent_ids.push_back(eid);
        }
    }
    out["evaluated_edge_count"] = (int)edge_diags.size();
    out["tangent_edge_ids"] = tangent_ids;
    out["non_tangent_edge_count"] = (int)non_tangent_ids.size();
    out["non_tangent_total_length_mm"] = non_tangent_len_mm;
    out["convex_edge_count"] = convex_count;
    out["concave_edge_count"] = concave_count;
    if (req_size > 0.0 && non_tangent_len_mm > 0.0) {
        // Circular fillet cross-section = (1 - pi/4) * R^2; 45-deg chamfer = 0.5 * d^2.
        const double factor = is_chamfer ? 0.5 : (1.0 - 0.7853981633974483);
        const double est_delta =
            factor * req_size * req_size * (concave_len_mm - convex_len_mm - unknown_len_mm);
        const double mag = factor * req_size * req_size * non_tangent_len_mm;
        const bool mixed = convex_count > 0 && concave_count > 0;
        const double lo = std::min(est_delta * 0.65, est_delta * 1.35) - (mixed ? 0.25 * mag : 0.0);
        const double hi = std::max(est_delta * 0.65, est_delta * 1.35) + (mixed ? 0.25 * mag : 0.0);
        out["estimated_material_delta_mm3"] = est_delta;
        out["suggested_expected_material_delta_mm3"] = {
            {"min", lo},
            {"max", hi},
        };
    }
    std::vector<DegenerateRoundPair> opposing_pairs;
    std::vector<DegenerateRoundPair> same_face_pairs;
    for (const auto &pair : deg_pairs) {
        if (pair.same_planar_face)
            same_face_pairs.push_back(pair);
        else
            opposing_pairs.push_back(pair);
    }
    if (!same_face_pairs.empty()) {
        out["same_face_tangent_warning"] = true;
        out["same_face_pair_count"] = (int)same_face_pairs.size();
        out["same_face_tangent_note"] =
            "Selected circular edges on the same planar face sit ~2*R apart (e.g. hole rim and "
            "outer arc); single_feature often succeeds while sequential mode may fail on the "
            "second edge; full_round does not apply.";
    }
    if (!is_chamfer && !opposing_pairs.empty()) {
        out["half_thickness_warning"] = true;
        out["half_thickness_warning_source"] = "twin_pairs";
        out["twin_pair_count"] = (int)opposing_pairs.size();
        std::set<int> group_a, group_b;
        for (const auto &pair : opposing_pairs) {
            if (group_a.count(pair.a) || group_b.count(pair.b)) {
                group_a.insert(pair.a);
                group_b.insert(pair.b);
            } else if (group_b.count(pair.a) || group_a.count(pair.b)) {
                group_b.insert(pair.a);
                group_a.insert(pair.b);
            } else {
                group_a.insert(pair.a);
                group_b.insert(pair.b);
            }
        }
        for (int eid : non_tangent_ids) {
            if (!group_a.count(eid) && !group_b.count(eid))
                group_a.insert(eid);
        }
        J ga = J::array(), gb = J::array();
        for (int eid : group_a)
            ga.push_back(eid);
        for (int eid : group_b)
            gb.push_back(eid);
        out["suggested_groups"] = {
            {{"name", "group_a"}, {"edge_ids", ga}},
            {{"name", "group_b"}, {"edge_ids", gb}},
        };
    } else if (!is_chamfer && req_size > 0.0) {
        // FEAT-161 (P1-4): even when edges are pre-split to one side of a thin
        // plate (so no opposing twin pairs exist inside the submitted set),
        // warn if any adjacent side wall's approx_width_mm <= 2 * R (+5%).
        J thin_wall_ids = J::array();
        double min_wall_width = -1.0;
        const double threshold = 2.0 * req_size * 1.05;
        for (const auto &entry : edge_diags) {
            if (!entry.is_object())
                continue;
            int eid = entry.value("edge_id", -1);
            if (entry.contains("dihedral_angle_deg") && entry["dihedral_angle_deg"].is_number() &&
                std::fabs(entry["dihedral_angle_deg"].get<double>() - 180.0) < 2.0) {
                continue;
            }
            if (!entry.contains("adjacent_surfaces") || !entry["adjacent_surfaces"].is_array())
                continue;
            double edge_min_w = -1.0;
            for (const auto &srec : entry["adjacent_surfaces"]) {
                if (!srec.is_object() || !srec.contains("approx_width_mm") ||
                    !srec["approx_width_mm"].is_number()) {
                    continue;
                }
                double w = srec["approx_width_mm"].get<double>();
                if (w > 1e-6 && (edge_min_w < 0.0 || w < edge_min_w))
                    edge_min_w = w;
            }
            if (edge_min_w > 0.0 && edge_min_w <= threshold) {
                if (eid > 0)
                    thin_wall_ids.push_back(eid);
                if (min_wall_width < 0.0 || edge_min_w < min_wall_width)
                    min_wall_width = edge_min_w;
            }
        }
        if (!thin_wall_ids.empty()) {
            out["half_thickness_warning"] = true;
            out["half_thickness_warning_source"] = "adjacent_wall_span";
            out["thin_wall_edge_ids"] = thin_wall_ids;
            out["min_adjacent_wall_width_mm"] = min_wall_width;
            out["half_thickness_note"] =
                "Requested radius is at or above half of an adjacent side-wall width "
                "(approx_width_mm <= 2*R). Keep opposing sides in separate round features "
                "or use surface_type='full_round'.";
        } else {
            out["half_thickness_warning"] = false;
        }
    } else {
        out["half_thickness_warning"] = false;
    }
    return out;
}

// BUG-333: detect large-radius concave fillets whose opposing valleys are closer than 2*R
// or whose radius greatly exceeds adjacent surface width (high risk of self-overlapping
// degenerate faces that silently corrupt STL export and downstream boolean cuts).
static J detect_concave_fillet_overlap_risks(const J &edge_diags, double req_size,
                                             double mm_scale) {
    J risks = J::array();
    if (!(req_size > 0.0) || !edge_diags.is_array())
        return risks;
    struct ConcaveEdge {
        int id;
        std::vector<std::array<double, 3>> pts;
    };
    std::vector<ConcaveEdge> concave_edges;
    for (const auto &ed : edge_diags) {
        if (!ed.is_object() || ed.value("edge_convexity", std::string("")) != "concave")
            continue;
        int eid = ed.value("edge_id", -1);
        if (eid <= 0)
            continue;
        std::vector<std::array<double, 3>> pts;
        if (sample_edge_points(eid, mm_scale, pts) && !pts.empty())
            concave_edges.push_back({eid, std::move(pts)});
        if (ed.contains("adjacent_surfaces") && ed["adjacent_surfaces"].is_array()) {
            double min_w = -1.0;
            int narrow_sid = -1;
            for (const auto &sf : ed["adjacent_surfaces"]) {
                if (sf.is_object() && sf.contains("approx_width_mm") &&
                    sf["approx_width_mm"].is_number()) {
                    double w = sf["approx_width_mm"].get<double>();
                    if (w > 1e-6 && (min_w < 0.0 || w < min_w)) {
                        min_w = w;
                        narrow_sid = sf.value("id", -1);
                    }
                }
            }
            if (min_w > 0.0 && req_size > min_w * 1.5) {
                risks.push_back(
                    {{"edge_id", eid},
                     {"surface_id", narrow_sid},
                     {"kind", "concave_fillet_overlap_risk"},
                     {"severity", "error"},
                     {"advisory", false},
                     {"requested_size_mm", req_size},
                     {"approx_surface_width_mm", min_w},
                     {"limiting_geometry_mm", min_w},
                     {"max_feasible_size_mm",
                      round_preview::conservative_max_feasible_size_mm(min_w)},
                     {"note",
                      "Requested concave round radius greatly exceeds adjacent surface width "
                      "(R > 1.5 * approx_width_mm); Creo may accept the feature with overlapping/"
                      "degenerate fillet faces that break STL export and downstream cuts. "
                      "Reduce radius below limiting_geometry_mm."}});
            }
        }
    }
    const double two_r = 2.0 * req_size;
    for (size_t i = 0; i < concave_edges.size(); ++i) {
        for (size_t j = i + 1; j < concave_edges.size(); ++j) {
            double min_dist = std::numeric_limits<double>::infinity();
            for (const auto &pa : concave_edges[i].pts) {
                for (const auto &pb : concave_edges[j].pts) {
                    const double dx = pa[0] - pb[0], dy = pa[1] - pb[1], dz = pa[2] - pb[2];
                    min_dist = std::min(min_dist, std::sqrt(dx * dx + dy * dy + dz * dz));
                }
            }
            if (std::isfinite(min_dist) && min_dist > 1e-3 && min_dist < two_r * 0.95) {
                risks.push_back(
                    {{"edge_id_1", concave_edges[i].id},
                     {"edge_id_2", concave_edges[j].id},
                     {"kind", "concave_fillet_overlap_risk"},
                     {"severity", "error"},
                     {"advisory", false},
                     {"requested_size_mm", req_size},
                     {"opposing_concave_distance_mm", min_dist},
                     {"limiting_geometry_mm", min_dist * 0.5},
                     {"max_feasible_size_mm",
                      round_preview::conservative_max_feasible_size_mm(min_dist * 0.5)},
                     {"note",
                      "Opposing concave edges are closer than 2*R; applying this round radius "
                      "causes opposing concave fillet faces to overlap/self-intersect, risking "
                      "degenerate solid topology, STL boundary-cycle failure, and broken cuts. "
                      "Reduce radius below half the opposing edge distance."}});
                if (risks.size() >= 16)
                    return risks;
            }
        }
    }
    return risks;
}

static J build_round_dry_run_preview(const J &op, const J &resolved_refs,
                                     const J &edge_filter_receipts, bool chamfer) {
    const MillimeterScale preview_scale =
        length_scale_to_mm((ProMdl)board, inspect_length_units(board));
    const double preview_mm_scale = preview_scale.known ? preview_scale.scale : 1.0;
    const double req_size = (op.contains("size") && op["size"].is_number())
                                ? op["size"].get<double>()
                                : ((op.contains("distance_1") && op["distance_1"].is_number())
                                       ? op["distance_1"].get<double>()
                                       : 0.0);
    J full_diags = diagnose_round_edges(resolved_refs, preview_mm_scale,
                                        std::min<size_t>(resolved_refs.size(), 256));
    J edge_diags = J::array();
    for (size_t di = 0; di < full_diags.size() && di < 10; ++di)
        edge_diags.push_back(full_diags[di]);
    J feasibility_warnings =
        round_preview::collect_feasibility_warnings(full_diags, req_size, chamfer);
    bool has_concave_overlap_risk = false;
    if (!chamfer && req_size > 0.0 && !full_diags.empty()) {
        J concave_risks =
            detect_concave_fillet_overlap_risks(full_diags, req_size, preview_mm_scale);
        if (!concave_risks.empty()) {
            has_concave_overlap_risk = true;
            for (auto &cr : concave_risks)
                feasibility_warnings.push_back(std::move(cr));
        }
    }
    if (!chamfer && !resolved_refs.empty()) {
        J tangent_warns =
            find_open_tangent_chain_warnings(resolved_refs, inspection(), preview_mm_scale);
        for (auto &tw : tangent_warns)
            feasibility_warnings.push_back(std::move(tw));
    }
    J preview = {{"dry_run", true},
                 {"resolved_count", (int)resolved_refs.size()},
                 {"resolved_references", resolved_refs},
                 {"edge_diagnostics", edge_diags},
                 {"edge_diagnostics_total", (int)full_diags.size()},
                 {"edge_diagnostics_truncated", full_diags.size() > 10},
                 {"duplicate_circle_pairs", round_preview::detect_duplicate_circle_pairs(
                                                resolved_refs, preview_scale, preview_mm_scale)},
                 {"radius_feasibility_warnings", std::move(feasibility_warnings)}};
    if (req_size > 0.0)
        preview["size"] = req_size;
    if (!edge_filter_receipts.empty())
        preview["edge_filter_matches"] = edge_filter_receipts;
    std::vector<DegenerateRoundPair> deg_pairs;
    if (!chamfer && req_size > 0.0) {
        deg_pairs = find_all_degenerate_full_round_pairs(resolved_refs, req_size, preview_mm_scale);
        std::vector<DegenerateRoundPair> opposing;
        for (const auto &p : deg_pairs) {
            if (!p.same_planar_face)
                opposing.push_back(p);
        }
        if (!opposing.empty())
            preview["degenerate_full_round"] = degenerate_full_round_json(
                opposing, req_size,
                degenerate_full_round_guidance(req_size, opposing.front(), opposing.size()));
    }
    J precheck = build_round_precheck_metrics(full_diags, deg_pairs, req_size, chamfer);
    if (has_concave_overlap_risk)
        precheck["concave_overlap_risk"] = true;
    preview["precheck"] = std::move(precheck);
    return preview;
}
