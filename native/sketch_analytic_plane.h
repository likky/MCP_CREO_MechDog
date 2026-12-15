#pragma once
// FEAT-158 (P1-1): reference-free analytic sketch plane builder extracted from
// generic_sketch.cpp to keep translation unit line counts under the native layout gate.

#include "generic_internal.h"
#include <cmath>
#include <string>

static int build_analytic_sketch_plane_surface(const J &p, const std::string &pts_label,
                                               const std::string &plane_label,
                                               V &requested_normal_out, bool *plane_reused_out,
                                               std::string *reused_plane_out,
                                               double *normal_offset_out) {
    V orig = vec(p.at("origin"));
    V n_vec = {}, u_vec = {}, v_vec = {};
    if (p.contains("u_axis") && p.contains("v_axis")) {
        u_vec = normalized(vec(p.at("u_axis")));
        V raw_v = vec(p.at("v_axis"));
        V v_perp = add(raw_v, scale(u_vec, -dot(raw_v, u_vec)));
        v_vec = normalized(v_perp);
        n_vec = normalized(cross(u_vec, v_vec));
        if (p.value("flip", false))
            n_vec = scale(n_vec, -1.0);
    } else {
        n_vec = normalized(vec(p.at("normal")));
        if (p.value("flip", false))
            n_vec = scale(n_vec, -1.0);
        if (p.contains("u_axis")) {
            V raw_u = vec(p.at("u_axis"));
            u_vec = normalized(add(raw_u, scale(n_vec, -dot(raw_u, n_vec))));
            v_vec = normalized(cross(n_vec, u_vec));
        } else if (p.contains("v_axis")) {
            V raw_v = vec(p.at("v_axis"));
            v_vec = normalized(add(raw_v, scale(n_vec, -dot(raw_v, n_vec))));
            u_vec = normalized(cross(v_vec, n_vec));
        } else {
            V pref = fabs(n_vec[0]) < 0.9 ? V{1, 0, 0} : V{0, 1, 0};
            u_vec = normalized(add(pref, scale(n_vec, -dot(pref, n_vec))));
            v_vec = normalized(cross(n_vec, u_vec));
        }
    }
    requested_normal_out = n_vec;
    const double normal_offset = dot(orig, n_vec);
    if (normal_offset_out)
        *normal_offset_out = normal_offset;
    int principal_axis = -1;
    if (fabs(n_vec[0]) > 1.0 - 1e-9 && fabs(orig[0]) <= 1e-7)
        principal_axis = 0;
    else if (fabs(n_vec[1]) > 1.0 - 1e-9 && fabs(orig[1]) <= 1e-7)
        principal_axis = 1;
    else if (fabs(n_vec[2]) > 1.0 - 1e-9 && fabs(orig[2]) <= 1e-7)
        principal_axis = 2;
    if (principal_axis >= 0) {
        if (plane_reused_out)
            *plane_reused_out = true;
        if (reused_plane_out)
            *reused_plane_out = principal_axis == 0 ? "YZ" : principal_axis == 1 ? "XZ" : "XY";
        J reference = {{"kind", "datum_plane"},
                       {"axis", principal_axis == 0   ? "x"
                                : principal_axis == 1 ? "y"
                                                      : "z"},
                       {"offset", 0}};
        ProSelection s = resolve(reference);
        ProModelitem mi;
        CK(ProSelectionModelitemGet(s, &mi));
        ProSelectionFree(&s);
        return mi.id;
    }
    if (plane_reused_out)
        *plane_reused_out = false;
    if (reused_plane_out)
        reused_plane_out->clear();
    const std::string p0_name = pts_label + "_a";
    const std::string p1_name = pts_label + "_b";
    const std::string p2_name = pts_label + "_c";
    V q1 = add(orig, scale(u_vec, 50.0));
    V q2 = add(orig, scale(v_vec, 50.0));
    J pt_op = {{"op", "datum_points"},
               {"label", pts_label},
               {"reference", {{"kind", "default_csys"}}},
               {"points", J::array({J{{"name", p0_name}, {"position", xyz(orig.data())}},
                                    J{{"name", p1_name}, {"position", xyz(q1.data())}},
                                    J{{"name", p2_name}, {"position", xyz(q2.data())}}})}};
    generic_points(pt_op);
    J pl_op = {{"op", "datum_plane"},
               {"label", plane_label},
               {"reference",
                {{"kind", "through_points"}, {"points", J::array({p0_name, p1_name, p2_name})}}}};
    J details = through_points_plane(pl_op);
    return details["plane_frame"]["surface_id"].get<int>();
}

// BUG-294: publish explicit analytic plane reuse metadata and warn when a
// non-zero origin has zero normal offset (e.g. origin=[0,0,1.9] with
// normal=[0,1,0]) so in-plane shifts cannot be mistaken for normal offsets.
static void append_analytic_plane_receipt(J &sketch_result, const Frame &frame) {
    if (!frame.analytic_plane)
        return;
    sketch_result["plane_reused"] = frame.plane_reused;
    sketch_result["origin_normal_offset_mm"] = frame.origin_normal_offset_mm;
    if (!frame.plane_reused)
        return;
    sketch_result["reused_principal_plane"] = frame.reused_principal_plane;
    const double origin_norm = sqrt(dot(frame.origin, frame.origin));
    if (origin_norm > 1e-6 && fabs(frame.origin_normal_offset_mm) <= 1e-7) {
        sketch_result["plane_reuse_warning"] = {
            {"code", "ANALYTIC_PLANE_REUSED_PRINCIPAL"},
            {"reused_principal_plane", frame.reused_principal_plane},
            {"origin_normal_offset_mm", frame.origin_normal_offset_mm},
            {"requested_origin", frame.origin},
            {"normal", frame.n},
            {"message",
             "Analytic plane has zero normal offset (dot(origin, normal)=0) and reused principal "
             "datum plane " +
                 frame.reused_principal_plane +
                 "; non-zero origin components only shift the 2D sketch origin in-plane. To offset "
                 "the plane along its normal, place the offset in the normal component of origin "
                 "or use plane='" +
                 frame.reused_principal_plane + "' with offset=..."}};
    }
}
