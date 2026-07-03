from pathlib import Path


def analyze_lunar_image(input_path, output_path, heatmap_path=None, region="unknown"):
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise RuntimeError(
            "OpenCV and NumPy are required. Install backend dependencies with "
            "`python -m pip install -r requirements.txt`."
        ) from exc

    image = cv2.imread(str(input_path))
    if image is None:
        raise ValueError("Invalid or unsupported image file.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)

    dark_mask = _build_dark_region_mask(blurred, np)
    contours, _ = cv2.findContours(dark_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detected_regions = []
    overlay = image.copy()
    heatmap_layer = np.zeros(gray.shape, dtype=np.uint8)

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 160:
            continue

        (x, y), radius = cv2.minEnclosingCircle(contour)
        if radius < 8:
            continue

        score = _score_candidate(area=area, radius=radius, region=region)
        center = (int(x), int(y))
        radius = int(radius)
        color = (0, 0, 255) if score >= 0.7 else (0, 165, 255)

        cv2.circle(overlay, center, radius, color, -1)
        cv2.circle(heatmap_layer, center, radius, int(score * 255), -1)
        cv2.circle(image, center, radius, color, 2)
        cv2.putText(
            image,
            f"{int(score * 100)}%",
            (max(0, center[0] - 18), max(18, center[1] - radius - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            1,
            cv2.LINE_AA,
        )

        detected_regions.append(
            {
                "x": center[0],
                "y": center[1],
                "radius": radius,
                "score": score,
                "reason": _candidate_reason(score, region),
            }
        )

    if detected_regions:
        cv2.addWeighted(overlay, 0.24, image, 0.76, 0, image)

    detected_regions.sort(key=lambda item: item["score"], reverse=True)
    top_regions = detected_regions[:20]
    confidence = _calculate_confidence(top_regions)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), image)

    if heatmap_path:
        _write_heatmap_image(original_image=image, heatmap_layer=heatmap_layer, output_path=heatmap_path)

    return {
        "confidence": confidence,
        "detected_regions": top_regions,
    }


def _build_dark_region_mask(blurred_gray, np):
    percentile_threshold = int(np.percentile(blurred_gray, 18))
    threshold = max(35, min(percentile_threshold, 80))
    _, dark_mask = cv2_threshold(blurred_gray, threshold)

    kernel = np.ones((5, 5), np.uint8)
    import cv2

    dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_OPEN, kernel)
    dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_CLOSE, kernel)
    return dark_mask


def cv2_threshold(blurred_gray, threshold):
    import cv2

    return cv2.threshold(blurred_gray, threshold, 255, cv2.THRESH_BINARY_INV)


def _score_candidate(area, radius, region):
    compactness_bonus = min(0.18, radius / 250)
    area_score = min(0.42, area / 9000)
    polar_bonus = 0.1 if region in {"north", "south"} else 0
    score = 0.32 + area_score + compactness_bonus + polar_bonus
    return round(min(score, 0.96), 2)


def _candidate_reason(score, region):
    if region in {"north", "south"} and score >= 0.7:
        return "dark polar crater-like region"
    if score >= 0.7:
        return "strong dark crater-like region"
    return "dark shadowed candidate region"


def _calculate_confidence(regions):
    if not regions:
        return 0

    scores = [region["score"] for region in regions[:8]]
    return round(sum(scores) / len(scores), 2)


def _write_heatmap_image(original_image, heatmap_layer, output_path):
    import cv2

    heatmap_layer = cv2.GaussianBlur(heatmap_layer, (31, 31), 0)
    colored_heatmap = cv2.applyColorMap(heatmap_layer, cv2.COLORMAP_JET)
    blended = cv2.addWeighted(original_image, 0.62, colored_heatmap, 0.38, 0)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), blended)
