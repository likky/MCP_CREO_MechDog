// Zero-material cut diagnostics and failure summary builder (extracted from generic_solid.cpp).
#pragma once

bool material_interval_along_normal(const V &origin, const V &normal, double &lo, double &hi,
                                    ProError &outline_code);

static J cut_geometry_context(const J &op, bool revolve, int direction_sign, double before_volume,
                              double after_volume, double removed, double threshold,
                              const J &depth_report, ProFeature &sketch_feature,
                              const std::string &applied_direction) {
    J context = {{"status", "no_material_removed"},
                 {"operation", revolve ? "revolve" : "extrude"},
                 {"mode", "cut"},
                 {"sketch", op.at("sketch")},
                 {"direction", applied_direction},
                 {"direction_sign", direction_sign},
                 {"volume_mm3",
                  {{"before", before_volume},
                   {"after", after_volume},
                   {"removed", removed},
                   {"zero_material_threshold", threshold}}},
                 {"note", "The frame is read from the sketch alias and the effective depth from "
                          "the created feature's element tree; the interval is derived from "
                          "those readings, not measured as a swept volume."}};
    const J *entry =
        op["sketch"].is_string() ? alias_entry(op["sketch"].get<std::string>()) : nullptr;
    J frame = {{"available", false}, {"source", "unavailable"}, {"reason", nullptr}};
    V origin = {}, normal = {};
    auto frame_vector = [](const J &value) {
        return value.is_array() && value.size() == 3 && value[0].is_number() &&
               value[1].is_number() && value[2].is_number();
    };
    if (entry && entry->is_object() && entry->contains("origin") && entry->contains("normal") &&
        frame_vector((*entry)["origin"]) && frame_vector((*entry)["normal"])) {
        origin = vec((*entry)["origin"]);
        normal = vec((*entry)["normal"]);
        frame = {{"available", true},
                 {"source", "sketch_alias"},
                 {"reason", nullptr},
                 {"origin_mm", (*entry)["origin"]},
                 {"normal", (*entry)["normal"]}};
        for (const char *key : {"u_axis", "v_axis", "surface_id", "section_normal_sign"})
            frame[key] = entry->contains(key) ? (*entry)[key] : J(nullptr);
    } else
        frame["reason"] = op["sketch"].is_string() ? "sketch_alias_unavailable"
                                                   : "sketch_reference_is_not_a_label";
    context["sketch_frame"] = frame;
    context["extrude_depth"] = revolve ? J(nullptr) : depth_report;
    context["revolve_angle_deg"] = revolve ? J(op.value("angle", 360.0)) : J(nullptr);
    J interval = {{"available", false},
                  {"source", "unavailable"},
                  {"reason", nullptr},
                  {"axis", nullptr},
                  {"origin_mm", nullptr},
                  {"start_offset_mm", nullptr},
                  {"end_offset_mm", nullptr},
                  {"start_point_mm", nullptr},
                  {"end_point_mm", nullptr},
                  {"effective_depth_type", nullptr},
                  {"effective_depth_mm", nullptr},
                  {"direction_sign", direction_sign}};
    const J effective_type = depth_report.value("effective_depth_type", J(nullptr));
    const J effective_depth = depth_report.value("effective_depth_mm", J(nullptr));
    if (effective_type.is_string())
        interval["effective_depth_type"] = effective_type;
    if (effective_depth.is_number())
        interval["effective_depth_mm"] = effective_depth;
    if (revolve)
        interval["reason"] = "revolve_cut_has_no_linear_depth";
    else if (!frame["available"].get<bool>())
        interval["reason"] = "sketch_frame_unavailable";
    else if (!effective_depth.is_number() || effective_depth.get<double>() <= 0.0)
        interval["reason"] =
            effective_type.is_string() && effective_type.get<std::string>() == "through_all"
                ? "through_all_has_no_finite_depth"
                : "effective_depth_unreadable";
    else {
        double depth = effective_depth.get<double>();
        bool symmetric =
            effective_type.is_string() && effective_type.get<std::string>() == "symmetric";
        double start = symmetric ? -depth / 2 : 0.0, end = symmetric ? depth / 2 : depth;
        V axis = scale(normal, (double)direction_sign);
        V start_point = add(origin, scale(axis, start));
        V end_point = add(origin, scale(axis, end));
        interval = {{"available", true},           {"source", "feature_tree_and_sketch_alias"},
                    {"reason", nullptr},           {"axis", axis},
                    {"origin_mm", origin},         {"start_offset_mm", start},
                    {"end_offset_mm", end},        {"start_point_mm", start_point},
                    {"end_point_mm", end_point},   {"effective_depth_type", effective_type},
                    {"effective_depth_mm", depth}, {"direction_sign", direction_sign}};
    }
    context["depth_interval_mm"] = interval;
    // FEAT-162 (P1-1): measure the existing solid's extent along both sides of the
    // sketch normal so callers can tell "direction flipped" from "cutting in empty air".
    if (!revolve && frame.value("available", false)) {
        double mat_lo = 0.0, mat_hi = 0.0;
        ProError mat_code = PRO_TK_NO_ERROR;
        if (material_interval_along_normal(origin, normal, mat_lo, mat_hi, mat_code)) {
            constexpr double eps = 1e-6;
            const bool pos_has = mat_hi > eps;
            const bool neg_has = mat_lo < -eps;
            J mat_info = {
                {"available", true},
                {"min", mat_lo},
                {"max", mat_hi},
                {"positive_side_mm",
                 pos_has ? J::array({std::max(0.0, mat_lo), mat_hi}) : J(nullptr)},
                {"negative_side_mm",
                 neg_has ? J::array({mat_lo, std::min(0.0, mat_hi)}) : J(nullptr)},
                {"positive_side_has_material", pos_has},
                {"negative_side_has_material", neg_has},
                {"query_code", (int)mat_code},
                {"basis", "conservative_orientation_box"},
            };
            context["material_interval_mm"] = mat_info;
        } else {
            context["material_interval_mm"] = {{"available", false}, {"query_code", (int)mat_code}};
        }
    }
    ProSection section = nullptr;
    const ProError copied = ProFeatureSectionCopy(&sketch_feature, 0, &section);
    if (copied == PRO_TK_NO_ERROR) {
        J summary;
        try {
            summary = section_profile_summary(section, "cut_no_material");
        } catch (...) {
            ProSectionFree(&section);
            throw;
        }
        CK(ProSectionFree(&section));
        for (const char *key : {"available", "query_code", "b_spline_entities", "closed_contours",
                                "open_ends", "solved_section_area_mm2"})
            if (summary.contains(key))
                context["native_section"][key] = summary[key];
        context["solved_section_area_mm2"] = summary.value("solved_section_area_mm2", J(nullptr));
    } else {
        context["native_section"] = {{"available", false}, {"query_code", copied}};
        context["solved_section_area_mm2"] = nullptr;
    }
    return context;
}

// The text stays a readable summary; the structured block is the receipt.
static std::string cut_no_material_failure(bool revolve, const J &context) {
    const bool regen_failed = context.value("feature_regeneration_failed", false);
    std::string message = std::string(revolve ? "Revolve" : "Extrude") +
                          (regen_failed ? " cut failed to regenerate and removed no material."
                                        : " cut removes no material.");
    const J &section = context["native_section"];
    const bool has_closed_bspline =
        section.value("b_spline_entities", 0) > 0 && section.value("closed_contours", 0) > 0;
    if (regen_failed) {
        int st = context.value("created_feature_status", -1);
        message +=
            " Creo left the cut feature in non-active status (ProFeatStatus=" + std::to_string(st) +
            "); this indicates a kernel boolean/regeneration failure (such as a tangent "
            "end cap, coplanar boundary, or complex fillet intersection) rather than "
            "necessarily missing material. Adjust the sketch offset or cut depth slightly "
            "so the cut cleanly enters and exits the solid.";
    }
    if (has_closed_bspline) {
        message += " The solved section contains a closed contour and B-splines. Creo can fail "
                   "regeneration or report zero removal for this combination. If an approximation "
                   "is acceptable, set approximation_segments on the b_spline entity (or "
                   "b_spline_cut_approximation_segments on the extrude) or provide a sampled "
                   "polyline.";
    } else if (!regen_failed) {
        message += " Check the sketch position, direction and depth against existing geometry.";
    }
    if (context.value("possible_geometry_degeneracy", false)) {
        message += " Note: the cut feature regenerated active and its extent overlaps the solid "
                   "bounding span yet volume remained unchanged; if the sketch clearly intersects "
                   "material, inspect upstream large-radius rounds or boolean features for "
                   "degenerate/self-overlapping surfaces.";
    }
    const J &frame = context["sketch_frame"];
    if (frame.value("available", false)) {
        const J &origin = frame["origin_mm"], &normal = frame["normal"];
        char numbers[256];
        std::snprintf(numbers, sizeof(numbers),
                      " Sketch origin (mm) = (%.6g, %.6g, %.6g); normal = (%.6g, %.6g, %.6g); "
                      "direction sign = %d.",
                      origin[0].get<double>(), origin[1].get<double>(), origin[2].get<double>(),
                      normal[0].get<double>(), normal[1].get<double>(), normal[2].get<double>(),
                      context["direction_sign"].get<int>());
        message += numbers;
    }
    const J &interval = context["depth_interval_mm"];
    if (interval.value("available", false)) {
        char numbers[192];
        std::snprintf(numbers, sizeof(numbers),
                      " Effective depth %.6g mm spans [%.6g, %.6g] mm along the reported axis.",
                      interval["effective_depth_mm"].get<double>(),
                      interval["start_offset_mm"].get<double>(),
                      interval["end_offset_mm"].get<double>());
        message += numbers;
    } else
        message += " Effective depth interval is unavailable (" +
                   interval["reason"].get<std::string>() + ").";
    if (!revolve && context.contains("feature_extent_mm") &&
        context["feature_extent_mm"].is_object()) {
        const J &fe = context["feature_extent_mm"];
        if (fe.contains("min") && fe["min"].is_array() && fe["min"].size() == 3 &&
            fe.contains("max") && fe["max"].is_array() && fe["max"].size() == 3) {
            char fe_buf[256];
            std::snprintf(fe_buf, sizeof(fe_buf),
                          " Actual created feature extent (mm): min=(%.6g, %.6g, %.6g) max=(%.6g, "
                          "%.6g, %.6g).",
                          fe["min"][0].get<double>(), fe["min"][1].get<double>(),
                          fe["min"][2].get<double>(), fe["max"][0].get<double>(),
                          fe["max"][1].get<double>(), fe["max"][2].get<double>());
            message += fe_buf;
        }
    } else if (!revolve && !regen_failed && context.value("created_feature_status", -1) == 0 &&
               interval.value("available", false) && context.contains("material_interval_mm") &&
               context["material_interval_mm"].is_object() &&
               context["material_interval_mm"].value("available", false)) {
        const J &mat = context["material_interval_mm"];
        const double mat_lo = mat["min"].get<double>();
        const double mat_hi = mat["max"].get<double>();
        const double s_off = interval["start_offset_mm"].get<double>();
        const double e_off = interval["end_offset_mm"].get<double>();
        const double d_sign = (double)interval.value("direction_sign", 1);
        const double cut_lo = std::min(s_off * d_sign, e_off * d_sign);
        const double cut_hi = std::max(s_off * d_sign, e_off * d_sign);
        if (cut_hi > mat_lo && cut_lo < mat_hi) {
            message += " Creo regenerated an active cut feature with zero created surfaces even "
                       "though depth_interval_mm overlaps the solid bounding box (sketch may lie "
                       "outside the target contour or a curved/fillet boolean miss occurred; try "
                       "placing the sketch closer to or inside the solid, or use start_offset).";
        }
    }
    message += " Confirm the reported interval still contains material: an earlier cut on the "
               "same band leaves nothing for a later cut to remove.";
    if (!revolve && context.contains("material_interval_mm") &&
        context["material_interval_mm"].is_object() &&
        context["material_interval_mm"].value("available", false)) {
        const J &mat = context["material_interval_mm"];
        const double mat_lo = mat["min"].get<double>();
        const double mat_hi = mat["max"].get<double>();
        const bool pos_has = mat.value("positive_side_has_material", false);
        const bool neg_has = mat.value("negative_side_has_material", false);
        const std::string dir = context.value("direction", std::string(""));
        char mat_buf[256];
        std::snprintf(mat_buf, sizeof(mat_buf),
                      " Existing solid spans [%.6g, %.6g] mm along sketch normal.", mat_lo, mat_hi);
        message += mat_buf;
        if (dir == "positive" && !pos_has && neg_has) {
            message += " Material lies on the negative side; retry with direction='negative' "
                       "or into_material=true.";
        } else if (dir == "negative" && !neg_has && pos_has) {
            message += " Material lies on the positive side; retry with direction='positive' "
                       "or into_material=true.";
        } else {
            message += " If unsure which side holds material, retry with into_material=true.";
        }
    } else if (!revolve) {
        message += " If unsure which side holds material, retry with into_material=true.";
    }
    message += " See cut_geometry_context in the operation result for the structured receipt.";
    return message;
}
