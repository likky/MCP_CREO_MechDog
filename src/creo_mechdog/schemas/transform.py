"""Assembly pose, rotation matrix and geometry transform models (DEV-118 / T3.2).

Moved verbatim out of :mod:`creo_mechdog.schema` so the public module stays a
facade. This module owns the rotation admission helpers, the assembly pose
model and the geometry transform create/update entries."""

from __future__ import annotations

import math
from typing import Annotated, Any, Literal

from pydantic import BeforeValidator, Field, model_validator

from creo_mechdog.rotation_admission import (
    ADMISSION_TOLERANCE,
    admission_status,
    tolerance_text,
    validate_tolerance,
)
from creo_mechdog.schema_base import Label, Point3, Positive, StrictModel


def _rotation_matrix_shape(value: Any) -> Any:
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError("rotation_matrix must be a nested 3x3 array")
    for row in value:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("rotation_matrix must be a nested 3x3 array")
        if any(type(v) not in (int, float) or not -math.inf < v < math.inf for v in row):
            raise ValueError("rotation_matrix requires finite real numbers")
    return value


def _rotation_matrix(value: Any, tolerance: float = ADMISSION_TOLERANCE) -> Any:
    _rotation_matrix_shape(value)
    status = admission_status(value, tolerance)
    residual = status["orthogonality_residual"]
    within = tolerance_text(tolerance)
    if not math.isfinite(residual) or residual > tolerance:
        raise ValueError(
            f"rotation_matrix must be orthogonal within {within} "
            f"(max |R*R^T-I| = {residual:.9g}); the input is echoed and never repaired, "
            "so supply exact orthonormal values, or pass rotation_input='orthonormalize' "
            "to Gram-Schmidt orthonormalize a rounded right-handed matrix (residual <= 1e-3). "
            "Creo 10 rejected every measured residual above 1e-7, so a larger "
            "rotation_tolerance cannot admit this pose"
        )
    determinant = status["determinant"]
    if abs(determinant - 1) > tolerance:
        if math.isfinite(determinant) and determinant < 0.0 and abs(determinant + 1.0) <= 1e-2:
            raise ValueError(
                f"CHIRAL_MIRROR_TRANSFORM: rotation_matrix determinant is {determinant:.9g} "
                "(det ≈ -1 indicates a left-handed reflection / mirrored component). "
                "Creo assemblies forbid improper rotations (ProAsmcompAssemble requires det = +1). "
                "Create a separate mirrored .prt (e.g. mirror with references=[{kind:'part'}], "
                "keep_original=false or a mirrored sketch) and assemble that part with a proper "
                "right-handed det = +1 rotation_matrix."
            )
        raise ValueError(
            f"rotation_matrix determinant must be +1 within {within} "
            f"(det = {determinant:.9g}); the input is echoed and never repaired, "
            "so supply a right-handed orthonormal basis"
        )
    return value


RotationMatrix = Annotated[
    list[Point3], Field(min_length=3, max_length=3), BeforeValidator(_rotation_matrix_shape)
]


#: BUG-045/FEAT-012: the one published mapping. Every pose field below states
#: it verbatim so the execute_plan schema (both assembly branches) cannot drift
#: from the native row-vector implementation.
ROTATION_CONVENTION = "row_vectors_local_to_parent"


ROTATION_FORMULA = "p_parent = p_local * rotation_matrix + translation"


class AssemblyPose(StrictModel):
    translation: Point3 = Field(
        default=[0, 0, 0],
        description=(
            "Translation in the parent frame's units (mm), added after the rotation: "
            f"{ROTATION_FORMULA}."
        ),
    )
    rotation: Point3 | None = Field(
        default=None,
        description=(
            "Euler angles in degrees, applied X then Y then Z and expanded to the same "
            "row-vector matrix; mutually exclusive with rotation_matrix. "
            f"Mapping: {ROTATION_FORMULA}."
        ),
    )
    rotation_matrix: RotationMatrix | None = Field(
        default=None,
        description=(
            f"Row-vector local-to-parent rotation: {ROTATION_FORMULA} "
            "(p_local is a row vector; the matrix is not a column-vector transpose). "
            "It is a 3x3 matrix whose rows are the local X/Y/Z axes in the parent frame, "
            "must be orthogonal (R*R^T = I) with determinant +1 within rotation_tolerance "
            "(default 1e-7), and is mutually exclusive with rotation (Euler). By default "
            "(rotation_input='as_given') the values are applied exactly as given: never "
            "transposed, orthonormalized or repaired. A pose table rounded to a few decimals "
            "usually fails the 1e-7 gate, so either pass rotation_input='orthonormalize' "
            "(FEAT-115, Gram-Schmidt repair within 1e-3) or orthonormalize on the client first "
            "(FEAT-112): x = normalize(X); y = normalize(Y - (Y.x)*x); z = cross(x, y); "
            "rows = [x, y, z]."
        ),
    )
    rotation_convention: Literal["row", "column"] | None = Field(
        default=None,
        description=(
            "Convention of rotation_matrix: 'row' (default) means "
            f"{ROTATION_FORMULA}; 'column' means p_parent(column) = R * p_local(column) + T "
            "and the matrix is transposed exactly once by the native entry. It only applies to "
            "an explicit rotation_matrix (Euler input is always row-vector). The request keeps "
            "the caller's array and convention; the admitted transform stays row-vector."
        ),
    )
    rotation_tolerance: Positive | None = Field(
        default=None,
        description=(
            "Optional admission tolerance for rotation_matrix orthogonality and determinant "
            "(default 1e-7, at most 1e-7). A tighter value is honoured without repairing the "
            "input; the echoed values remain exactly the caller's input. The ceiling equals the "
            "measured Creo 10 boundary, so a larger value would admit a pose the kernel rejects "
            "with code -2 and is refused. The native helper applies the same effective value."
        ),
    )
    rotation_input: Literal["as_given", "orthonormalize"] | None = Field(
        default=None,
        description=(
            "FEAT-115: how rotation_matrix is admitted. 'as_given' (default) applies the "
            "matrix verbatim and enforces the 1e-7 kernel gate without repair. "
            "'orthonormalize' explicitly Gram-Schmidt orthonormalizes a near-orthonormal "
            "right-handed pose table (orthogonality residual and |det-1| <= 1e-3) before "
            "the 1e-7 gate and records {applied, original_residual, final_residual, "
            "max_angle_deg, max_scale_error} in orthonormalized."
        ),
    )
    orthonormalized: dict[str, Any] | None = Field(
        default=None,
        description="Receipt populated when rotation_input='orthonormalize' repaired a rounded matrix.",
    )
    transform_13: list[float] | None = Field(
        default=None,
        exclude=True,
        description=(
            "FEAT-183: cross-software 13-tuple pose [r00..r22, tx, ty, tz, scale] (e.g. "
            "SolidWorks MathTransform.ArrayData). Unpacked into rotation_matrix (3x3 row-vector "
            "by default; pass rotation_convention='column' if column-vector) and translation (mm). "
            "Mutually exclusive with rotation, rotation_matrix, and non-zero translation."
        ),
    )
    transform_13_length_unit: Literal["m", "mm"] = Field(
        default="m",
        exclude=True,
        description=(
            "Unit of the translation entries transform_13[9:12]: 'm' (default, scaled ×1000 "
            "to mm) or 'mm' (used as-is)."
        ),
    )

    @model_validator(mode="before")
    @classmethod
    def matrix_tolerance_valid(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        tolerance = validate_tolerance(data.get("rotation_tolerance"))
        convention = data.get("rotation_convention")
        rotation_input = data.get("rotation_input")
        if rotation_input not in (None, "as_given", "orthonormalize"):
            raise ValueError("rotation_input must be 'as_given' or 'orthonormalize'")
        t13 = data.get("transform_13")
        if t13 is not None:
            t13_unit = data.get("transform_13_length_unit", "m")
            if t13_unit not in ("m", "mm"):
                raise ValueError("transform_13_length_unit must be 'm' or 'mm'")
            if (
                not isinstance(t13, list)
                or len(t13) != 13
                or any(
                    isinstance(v, bool)
                    or not isinstance(v, (int, float))
                    or not math.isfinite(float(v))
                    for v in t13
                )
            ):
                raise ValueError(
                    "transform_13 must be a list of exactly 13 finite numbers "
                    "[r00,r01,r02, r10,r11,r12, r20,r21,r22, tx,ty,tz, scale]"
                )
            if data.get("rotation_matrix") is not None or data.get("rotation") is not None:
                raise ValueError(
                    "transform_13 is mutually exclusive with rotation and rotation_matrix"
                )
            raw_t = data.get("translation")
            if isinstance(raw_t, list) and len(raw_t) == 3:
                if any(
                    isinstance(v, (int, float))
                    and not isinstance(v, bool)
                    and abs(float(v)) > 1e-12
                    for v in raw_t
                ):
                    raise ValueError(
                        "transform_13 includes translation and cannot be combined with a non-zero "
                        "translation field"
                    )
            scale_val = float(t13[12])
            if abs(scale_val - 1.0) > 1e-4:
                raise ValueError(
                    f"transform_13 scale component (index 12) must be 1.0 (got {scale_val:.9g}); "
                    "non-unit scale is not supported in assembly placement"
                )
            t_scale = 1000.0 if t13_unit == "m" else 1.0
            data = dict(data)
            data["rotation_matrix"] = [
                [float(t13[0]), float(t13[1]), float(t13[2])],
                [float(t13[3]), float(t13[4]), float(t13[5])],
                [float(t13[6]), float(t13[7]), float(t13[8])],
            ]
            data["translation"] = [
                float(t13[9]) * t_scale,
                float(t13[10]) * t_scale,
                float(t13[11]) * t_scale,
            ]
        if data.get("rotation_matrix") is None:
            if data.get("rotation_tolerance") is not None:
                raise ValueError(
                    "rotation_tolerance only applies to an explicit rotation_matrix; the Euler "
                    "expansion is always admitted at the published 1e-7"
                )
            if convention is not None:
                raise ValueError(
                    "rotation_convention only applies to an explicit rotation_matrix; the Euler "
                    "expansion is always row-vector"
                )
            if rotation_input is not None:
                raise ValueError(
                    "rotation_input only applies to an explicit rotation_matrix; the Euler "
                    "expansion is always orthonormal"
                )
            return data
        # FEAT-012/T2: the gate always measures the canonical row matrix. A column
        # input is transposed for validation only; the request itself is unchanged.
        matrix = data["rotation_matrix"]
        if convention is None or convention == "row":
            canonical = matrix
        elif convention == "column":
            if (
                isinstance(matrix, list)
                and len(matrix) == 3
                and all(isinstance(row, list) and len(row) == 3 for row in matrix)
            ):
                canonical = [list(column) for column in zip(*matrix, strict=True)]
            else:
                canonical = matrix
        else:
            raise ValueError("rotation_convention must be row or column")
        if rotation_input == "orthonormalize":
            from creo_mechdog.rotation_admission import orthonormalize_rotation_matrix

            data = dict(data)
            ortho, receipt = orthonormalize_rotation_matrix(canonical)
            canonical = ortho
            if convention == "column":
                data["rotation_matrix"] = [list(column) for column in zip(*ortho, strict=True)]
            else:
                data["rotation_matrix"] = ortho
            if not isinstance(data.get("orthonormalized"), dict):
                data["orthonormalized"] = receipt
        try:
            _rotation_matrix(canonical, tolerance)
        except ValueError as error:
            if convention == "column":
                raise ValueError(
                    f"{error} (measured as the canonical row form of a column-vector input)"
                ) from None
            raise
        return data

    @model_validator(mode="after")
    def orientation_valid(self):
        if self.rotation_matrix is not None:
            if self.rotation is not None:
                raise ValueError("rotation and rotation_matrix are mutually exclusive")
        elif self.rotation is None:
            self.rotation = [0, 0, 0]
        return self


def equivalent_rotation_deg(value: float) -> float:
    """Map an angle into (-180, 180] so a rejected request can name the usable value."""
    angle = math.fmod(value, 360.0)
    if angle <= -180.0:
        angle += 360.0
    elif angle > 180.0:
        angle -= 360.0
    return angle


def _check_rotation(rotation: list[float]) -> None:
    """BUG-111: the kernel is usable inside (-180, 180]; refuse anything else early.

    The old +/-360 bound let 225 deg through to a bare ``-1``. The message names
    the equivalent angle instead of silently rewriting the request.
    """
    for axis, value in enumerate(rotation):
        if abs(value) > 180:
            raise ValueError(
                f"rotation[{axis}]={value:g} deg is outside the supported range of "
                f"-180..180 deg; use the equivalent {equivalent_rotation_deg(value):g} deg"
            )


class GeometryTransformOp(StrictModel):
    op: Literal["geometry_transform"]
    label: Label
    references: Annotated[list[dict[str, Any]], Field(min_length=1, max_length=100)]
    translation: Point3 = [0, 0, 0]
    rotation: Point3 = [0, 0, 0]
    coordinate_system: dict[str, Any] = {"kind": "default_csys"}
    keep_original: bool = False

    @model_validator(mode="after")
    def valid_transform(self):
        if all(abs(v) < 1e-9 for v in self.translation + self.rotation):
            raise ValueError("At least one translation/rotation must be nonzero")
        kinds = {r.get("kind") for r in self.references}
        if "body" in kinds and kinds != {"body"}:
            raise ValueError("Body and quilt/datum transformations cannot be mixed")
        if not kinds <= {
            "body",
            "quilt",
            "quilt_feature",
            "curve",
            "axis",
            "point",
            "csys",
            "datum_feature",
            "datum_axis_feature",
            "datum_csys_feature",
            "datum_point_feature",
        }:
            raise ValueError("Transform accepts whole bodies or supported quilts/datums/curves")
        if self.coordinate_system.get("kind") not in {"default_csys", "csys", "datum_csys_feature"}:
            raise ValueError("Transformation frame must be a coordinate system")
        if any(abs(v) > 100000 for v in self.translation):
            raise ValueError("Translation is outside the supported range")
        _check_rotation(self.rotation)
        return self


class TransformUpdateOp(StrictModel):
    op: Literal["set_geometry_transform"]
    feature: Label
    translation: Point3
    rotation: Point3

    @model_validator(mode="after")
    def bounded_values(self):
        if any(abs(v) > 100000 for v in self.translation):
            raise ValueError("Translation is outside the supported range")
        _check_rotation(self.rotation)
        return self
