#pragma once

// FEAT-210: G1 tangent-chain propagation for edge_filter and open-tangent-chain
// precheck diagnostics for round dry_run.

#include "edge_dihedral.h"
#include "generic_api.h"

#include <algorithm>
#include <cmath>
#include <map>
#include <queue>
#include <set>
#include <vector>

struct EdgeEndpointGeom {
    int id = -1;
    bool valid = false;
    V p[2]{};
    V out_tan[2]{};
    std::vector<int> adj_surfs;
};

inline EdgeEndpointGeom extract_edge_endpoint_geom(const J &edge, double mm_scale) {
    EdgeEndpointGeom g;
    g.id = edge.value("id", -1);
    if (g.id < 0)
        return g;
    if (edge.contains("adjacent_surfaces") && edge.at("adjacent_surfaces").is_array()) {
        for (const auto &s : edge.at("adjacent_surfaces")) {
            if (s.is_number_integer())
                g.adj_surfs.push_back(s.get<int>());
        }
    }
    const bool is_arc = edge.contains("arc") && edge.at("arc").is_object();
    const bool has_start_end = edge.contains("start") && edge.contains("end") &&
                               edge.at("start").is_array() && edge.at("end").is_array();
    if (!is_arc && has_start_end) {
        const V p0 = scale(vec(edge["start"]), mm_scale);
        const V p1 = scale(vec(edge["end"]), mm_scale);
        const V d = {p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]};
        const double len = std::sqrt(dot(d, d));
        if (len > 1e-9) {
            const V u = {d[0] / len, d[1] / len, d[2] / len};
            g.p[0] = p0;
            g.p[1] = p1;
            g.out_tan[0] = {-u[0], -u[1], -u[2]};
            g.out_tan[1] = u;
            g.valid = true;
        }
    } else if (is_arc) {
        const J &arc = edge.at("arc");
        if (arc.contains("origin") && arc.contains("v1") && arc.contains("v2") &&
            arc.contains("radius") && arc.contains("start_angle") && arc.contains("end_angle")) {
            const V c = scale(vec(arc.at("origin")), mm_scale);
            const V x = normalized(vec(arc.at("v1")));
            const V y = normalized(vec(arc.at("v2")));
            const double r = arc.at("radius").get<double>() * mm_scale;
            const double a0 = arc.at("start_angle").get<double>();
            const double a1 = arc.at("end_angle").get<double>();
            if (r > 1e-9 && std::fabs(a1 - a0) > 1e-9) {
                const double s = (a1 >= a0) ? 1.0 : -1.0;
                auto eval_pt = [&](double a) -> V {
                    return {c[0] + r * (x[0] * std::cos(a) + y[0] * std::sin(a)),
                            c[1] + r * (x[1] * std::cos(a) + y[1] * std::sin(a)),
                            c[2] + r * (x[2] * std::cos(a) + y[2] * std::sin(a))};
                };
                auto eval_tan = [&](double a) -> V {
                    V t = {s * (-x[0] * std::sin(a) + y[0] * std::cos(a)),
                           s * (-x[1] * std::sin(a) + y[1] * std::cos(a)),
                           s * (-x[2] * std::sin(a) + y[2] * std::cos(a))};
                    return normalized(t);
                };
                g.p[0] = eval_pt(a0);
                g.p[1] = eval_pt(a1);
                const V t0 = eval_tan(a0);
                const V t1 = eval_tan(a1);
                g.out_tan[0] = {-t0[0], -t0[1], -t0[2]};
                g.out_tan[1] = t1;
                g.valid = true;
            }
        }
    } else if (board) {
        // BUG-332: evaluate spline/freeform edges via ProEdgeXyzdataEval so 3D
        // cylinder-cylinder intersection curves participate in G1 tangent-chain
        // propagation and open_tangent_chain diagnostics.
        ProEdge pe = nullptr;
        if (ProEdgeInit((ProSolid)board, g.id, &pe) == PRO_TK_NO_ERROR && pe) {
            ProVector xyz0 = {}, d0 = {}, xyz1 = {}, d1 = {};
            if (ProEdgeXyzdataEval(pe, 0.0, xyz0, d0, nullptr, nullptr) == PRO_TK_NO_ERROR &&
                ProEdgeXyzdataEval(pe, 1.0, xyz1, d1, nullptr, nullptr) == PRO_TK_NO_ERROR) {
                const double l0 = std::sqrt(d0[0] * d0[0] + d0[1] * d0[1] + d0[2] * d0[2]);
                const double l1 = std::sqrt(d1[0] * d1[0] + d1[1] * d1[1] + d1[2] * d1[2]);
                if (l0 > 1e-9 && l1 > 1e-9) {
                    g.p[0] = {xyz0[0] * mm_scale, xyz0[1] * mm_scale, xyz0[2] * mm_scale};
                    g.p[1] = {xyz1[0] * mm_scale, xyz1[1] * mm_scale, xyz1[2] * mm_scale};
                    g.out_tan[0] = {-d0[0] / l0, -d0[1] / l0, -d0[2] / l0};
                    g.out_tan[1] = {d1[0] / l1, d1[1] / l1, d1[2] / l1};
                    g.valid = true;
                }
            }
        }
    }
    return g;
}

inline bool edges_share_adjacent_surface(const EdgeEndpointGeom &a, const EdgeEndpointGeom &b) {
    for (int sa : a.adj_surfs) {
        for (int sb : b.adj_surfs) {
            if (sa == sb)
                return true;
        }
    }
    return false;
}

// BUG-332: two G1-tangent edges normally share an adjacent surface, except at a
// dual-cylinder seam split (e.g. equal-diameter T-pipe intersection splines where
// both cylinders split at x=0). Allow propagation when they either share a surface
// or both are non-empty-adjacency edges meeting G1-tangentially (perpendicular
// seam lines fail edges_are_g1_tangent because dot ~ 0).
inline bool edges_g1_chain_compatible(const EdgeEndpointGeom &a, const EdgeEndpointGeom &b) {
    if (edges_share_adjacent_surface(a, b))
        return true;
    return !a.adj_surfs.empty() && !b.adj_surfs.empty();
}

inline bool edges_are_g1_tangent(const EdgeEndpointGeom &a, const EdgeEndpointGeom &b,
                                 double dist_tol_mm = 0.005, double cos_tol = -0.999390827) {
    if (!a.valid || !b.valid || a.id == b.id)
        return false;
    for (int i = 0; i < 2; ++i) {
        for (int j = 0; j < 2; ++j) {
            const double dx = a.p[i][0] - b.p[j][0];
            const double dy = a.p[i][1] - b.p[j][1];
            const double dz = a.p[i][2] - b.p[j][2];
            if (dx * dx + dy * dy + dz * dz <= dist_tol_mm * dist_tol_mm) {
                const double d = dot(a.out_tan[i], b.out_tan[j]);
                if (d <= cos_tol)
                    return true;
            }
        }
    }
    return false;
}

inline J find_open_tangent_chain_warnings(const J &resolved_refs, const J &state, double mm_scale) {
    J warnings = J::array();
    if (!state.contains("edges") || !state.at("edges").is_array())
        return warnings;
    std::set<int> selected_ids;
    for (const auto &ref : resolved_refs) {
        if (!ref.is_object())
            continue;
        const J &target = (ref.contains("edge") && ref["edge"].is_object()) ? ref["edge"] : ref;
        if (target.contains("id") && target["id"].is_number_integer())
            selected_ids.insert(target["id"].get<int>());
    }
    if (selected_ids.empty())
        return warnings;

    std::vector<EdgeEndpointGeom> geoms;
    geoms.reserve(state.at("edges").size());
    std::map<int, size_t> index_by_id;
    for (const auto &edge : state.at("edges")) {
        EdgeEndpointGeom g = extract_edge_endpoint_geom(edge, mm_scale);
        if (g.valid) {
            index_by_id[g.id] = geoms.size();
            geoms.push_back(std::move(g));
        }
    }

    for (int sid : selected_ids) {
        auto it = index_by_id.find(sid);
        if (it == index_by_id.end())
            continue;
        const EdgeEndpointGeom &sg = geoms[it->second];
        std::vector<int> missing;
        for (const auto &cand : geoms) {
            if (selected_ids.count(cand.id))
                continue;
            if (!edges_g1_chain_compatible(sg, cand))
                continue;
            if (!edges_are_g1_tangent(sg, cand))
                continue;
            const EdgeDihedralInfo dinfo = eval_edge_dihedral_info(cand.id);
            if (dinfo.valid && (dinfo.dihedral_deg <= 1.0 || dinfo.dihedral_deg >= 179.0))
                continue;
            missing.push_back(cand.id);
        }
        if (!missing.empty()) {
            std::sort(missing.begin(), missing.end());
            warnings.push_back(
                {{"edge_id", sid},
                 {"kind", "open_tangent_chain"},
                 {"severity", "warning"},
                 {"advisory", true},
                 {"missing_tangent_neighbor_ids", J(missing)},
                 {"note",
                  "Selected edge terminates at a G1-tangent transition to unselected neighbor "
                  "edge(s); Creo solid round often fails at open tangent transitions. Add "
                  "propagate_tangent_chain: true to edge_filter or include the listed neighbor "
                  "edge(s)."}});
        }
    }
    return warnings;
}
