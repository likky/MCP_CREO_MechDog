#pragma once

#include <cctype>
#include <cmath>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

#include <ProSurface.h>
#include "generic_api.h"

// FEAT-161 (P1-2): resolve edge_filter.on_face when given as a geometric plane
// {kind: "plane", normal: [nx, ny, nz], offset: d_mm, tolerance_mm?: tol}.
// Matches every planar surface in state["surfaces"] whose normal is parallel
// (|dot(face_n, req_n)| >= 1 - 1e-4) and whose origin satisfies
// |dot(origin_mm, req_n) - offset| <= tol_mm.
inline std::set<int> resolve_on_face_plane_ids(const nlohmann::json &on_face,
                                               const nlohmann::json &state, double mm_scale) {
    std::set<int> ids;
    if (!on_face.is_object() || on_face.value("kind", "") != "plane")
        return ids;
    if (!on_face.contains("normal") || !on_face["normal"].is_array() ||
        on_face["normal"].size() != 3 || !on_face.contains("offset") ||
        !on_face["offset"].is_number()) {
        throw std::runtime_error(
            "on_face plane requires normal:[nx,ny,nz] and numeric offset (mm)");
    }
    double nx = on_face["normal"][0].get<double>();
    double ny = on_face["normal"][1].get<double>();
    double nz = on_face["normal"][2].get<double>();
    const double norm = std::sqrt(nx * nx + ny * ny + nz * nz);
    if (norm <= 1e-12)
        throw std::runtime_error("on_face plane normal must be non-zero");
    nx /= norm;
    ny /= norm;
    nz /= norm;
    const double offset = on_face["offset"].get<double>();
    const double tol_mm = on_face.value("tolerance_mm", 0.01);
    const auto &surfaces = state.value("surfaces", nlohmann::json::array());
    if (!surfaces.is_array())
        return ids;
    for (const auto &surface : surfaces) {
        if (!surface.is_object() || surface.value("type", -1) != PRO_SRF_PLANE)
            continue;
        if (!surface.contains("id") || !surface["id"].is_number_integer())
            continue;
        if (!surface.contains("normal") || !surface["normal"].is_array() ||
            surface["normal"].size() != 3 || !surface.contains("origin") ||
            !surface["origin"].is_array() || surface["origin"].size() != 3) {
            continue;
        }
        double fx = surface["normal"][0].get<double>();
        double fy = surface["normal"][1].get<double>();
        double fz = surface["normal"][2].get<double>();
        const double fnorm = std::sqrt(fx * fx + fy * fy + fz * fz);
        if (fnorm <= 1e-12)
            continue;
        fx /= fnorm;
        fy /= fnorm;
        fz /= fnorm;
        const double cos_ang = std::fabs(fx * nx + fy * ny + fz * nz);
        if (cos_ang < 0.9999)
            continue;
        const double ox = surface["origin"][0].get<double>() * mm_scale;
        const double oy = surface["origin"][1].get<double>() * mm_scale;
        const double oz = surface["origin"][2].get<double>() * mm_scale;
        const double face_offset = ox * nx + oy * ny + oz * nz;
        if (std::fabs(face_offset - offset) <= tol_mm)
            ids.insert(surface["id"].get<int>());
    }
    return ids;
}

inline bool edge_matches_on_face(const nlohmann::json &on_face, const nlohmann::json &edge,
                                 const std::set<int> *plane_ids) {
    if (!edge.contains("adjacent_surfaces") || !edge.at("adjacent_surfaces").is_array())
        return false;
    const auto &faces = edge.at("adjacent_surfaces");
    if (on_face.value("kind", "") == "plane") {
        if (!plane_ids || plane_ids->empty())
            return false;
        for (const auto &fid : faces) {
            if (fid.is_number_integer() && plane_ids->count(fid.get<int>()))
                return true;
        }
        return false;
    }
    const int target_id = on_face.at("id").get<int>();
    for (const auto &fid : faces) {
        if (fid.is_number_integer() && fid.get<int>() == target_id)
            return true;
    }
    return false;
}

inline bool selector_edge_on_face(const J &selector, const J &edge) {
    if (!selector.contains("on_face"))
        return true;
    return edge_matches_on_face(selector.at("on_face"), edge, nullptr);
}

// FEAT-167 (N8): adjacent surface type filtering for edge_filter.
inline std::vector<std::string> parse_wanted_adjacent_surface_types(const J &filter) {
    std::vector<std::string> wanted;
    if (!filter.contains("adjacent_surface_types") ||
        !filter.at("adjacent_surface_types").is_array())
        return wanted;
    for (const auto &v : filter.at("adjacent_surface_types")) {
        if (!v.is_string())
            continue;
        std::string s = v.get<std::string>();
        for (char &ch : s)
            ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
        if (!s.empty())
            wanted.push_back(std::move(s));
    }
    return wanted;
}

inline std::map<int, int> build_surface_type_map(const J &state) {
    std::map<int, int> surface_type_by_id;
    if (!state.contains("surfaces") || !state.at("surfaces").is_array())
        return surface_type_by_id;
    for (const auto &srf : state.at("surfaces")) {
        if (srf.contains("id") && srf.at("id").is_number_integer() && srf.contains("type") &&
            srf.at("type").is_number_integer()) {
            surface_type_by_id[srf.at("id").get<int>()] = srf.at("type").get<int>();
        }
    }
    return surface_type_by_id;
}

inline bool edge_surface_type_matches(int raw_type, const std::string &want) {
    if (want == "any")
        return true;
    if (want == "plane" || want == "planar")
        return raw_type == PRO_SRF_PLANE;
    if (want == "non_planar" || want == "nonplanar")
        return raw_type != PRO_SRF_PLANE;
    if (want == "cylinder" || want == "cylindrical")
        return raw_type == PRO_SRF_CYL;
    if (want == "cone" || want == "conical")
        return raw_type == PRO_SRF_CONE;
    if (want == "torus" || want == "toroidal")
        return raw_type == PRO_SRF_TORUS;
    if (want == "ruled")
        return raw_type == PRO_SRF_RUL;
    if (want == "revolved")
        return raw_type == PRO_SRF_REV;
    if (want == "spline" || want == "b_spline" || want == "freeform") {
        return raw_type == PRO_SRF_SPL || raw_type == PRO_SRF_B_SPL ||
               raw_type == PRO_SRF_SPL2DER || raw_type == PRO_SRF_COONS ||
               raw_type == PRO_SRF_FIL || raw_type == PRO_SRF_TABCYL;
    }
    return false;
}

inline bool edge_match_surface_types_distinct(const std::vector<int> &adj_types,
                                              const std::vector<std::string> &wanted_types,
                                              size_t want_idx, std::vector<bool> &used) {
    if (want_idx >= wanted_types.size())
        return true;
    const std::string &want = wanted_types[want_idx];
    for (size_t i = 0; i < adj_types.size(); ++i) {
        if (used[i])
            continue;
        if (edge_surface_type_matches(adj_types[i], want)) {
            used[i] = true;
            if (edge_match_surface_types_distinct(adj_types, wanted_types, want_idx + 1, used))
                return true;
            used[i] = false;
        }
    }
    return false;
}

inline bool edge_matches_adjacent_surface_types(const J &edge,
                                                const std::vector<std::string> &wanted_types,
                                                const std::map<int, int> &surface_type_by_id) {
    if (wanted_types.empty())
        return true;
    if (!edge.contains("adjacent_surfaces") || !edge.at("adjacent_surfaces").is_array())
        return false;
    // BUG-332: match wanted_types as a multiset against distinct adjacent faces so
    // ["cylinder", "cylinder"] strictly requires two distinct cylindrical faces
    // instead of matching a plane+cylinder rim twice against the same cylinder.
    std::vector<int> adj_types;
    for (const auto &got : edge.at("adjacent_surfaces")) {
        if (!got.is_number_integer())
            continue;
        auto it = surface_type_by_id.find(got.get<int>());
        if (it != surface_type_by_id.end())
            adj_types.push_back(it->second);
    }
    if (adj_types.size() < wanted_types.size())
        return false;
    std::vector<bool> used(adj_types.size(), false);
    return edge_match_surface_types_distinct(adj_types, wanted_types, 0, used);
}

// BUG-289 (N8): check whether an edge lies within optional x/y/z ranges (mm),
// testing actual arc points (start/mid/end, not circle center) and freeform
// spline sampled points (curve_start/curve_midpoint/curve_end).
template <typename PointInRange>
inline bool edge_in_xyz_ranges(const J &edge, bool has_start_end, bool is_arc, double mm_scale,
                               double tol_mm, PointInRange &&point_in_ranges) {
    if (has_start_end) {
        const V p0 = scale(vec(edge["start"]), mm_scale);
        const V p1 = scale(vec(edge["end"]), mm_scale);
        return point_in_ranges(p0, tol_mm) && point_in_ranges(p1, tol_mm);
    }
    if (is_arc) {
        const J &arc = edge.at("arc");
        const V c = scale(vec(arc.at("origin")), mm_scale);
        const V ax = normalized(vec(arc.at("v1")));
        const V ay = normalized(vec(arc.at("v2")));
        const double r = arc.at("radius").get<double>() * mm_scale;
        const double a0 = arc.at("start_angle").get<double>();
        const double a1 = arc.at("end_angle").get<double>();
        const double am = 0.5 * (a0 + a1);
        auto arc_pt = [&](double a) -> V {
            return {c[0] + r * (ax[0] * std::cos(a) + ay[0] * std::sin(a)),
                    c[1] + r * (ax[1] * std::cos(a) + ay[1] * std::sin(a)),
                    c[2] + r * (ax[2] * std::cos(a) + ay[2] * std::sin(a))};
        };
        return point_in_ranges(arc_pt(a0), tol_mm) && point_in_ranges(arc_pt(am), tol_mm) &&
               point_in_ranges(arc_pt(a1), tol_mm);
    }
    if (edge.contains("curve_start") && edge.contains("curve_end") &&
        edge.at("curve_start").is_array() && edge.at("curve_end").is_array()) {
        const V p0 = scale(vec(edge["curve_start"]), mm_scale);
        const V p1 = scale(vec(edge["curve_end"]), mm_scale);
        if (!point_in_ranges(p0, tol_mm) || !point_in_ranges(p1, tol_mm))
            return false;
        if (edge.contains("curve_midpoint") && edge.at("curve_midpoint").is_array()) {
            const V pm = scale(vec(edge["curve_midpoint"]), mm_scale);
            return point_in_ranges(pm, tol_mm);
        }
        return true;
    }
    return false;
}
