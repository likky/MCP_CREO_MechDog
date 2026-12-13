#pragma once

#include <cmath>
#include <set>
#include <stdexcept>
#include <string>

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
