import argparse
import io
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from PIL import Image


def process_grayscale_image(
    filename: str,
    content: bytes,
    output_dir: Path,
    thresh: int = 180,
    blur_size: int = 5,
    local_size: int = 9,
    levels: int = 8,
    show_plot: bool = True,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    pil_im = Image.open(io.BytesIO(content))
    gray_uint8 = np.array(pil_im.convert("L"), dtype=np.uint8)
    gray_float = gray_uint8.astype(np.float32)
    h, w = gray_uint8.shape
    total_pixels = gray_uint8.size

    print(f"=== File: {filename} ===")
    print(f"PIL size (width x height): {pil_im.width} x {pil_im.height}")
    print(f"Grayscale array shape: {gray_uint8.shape} | dtype: {gray_uint8.dtype}")
    print(
        f"Min: {gray_uint8.min()} | Max: {gray_uint8.max()} | "
        f"Mean: {gray_uint8.mean():.1f} | Std: {gray_uint8.std():.1f}"
    )

    # 1. Thresholding & Boolean Mask
    bright_mask = gray_uint8 > thresh
    bright_count = int(np.sum(bright_mask))
    bright_pct = (bright_count / total_pixels) * 100
    binary_mask_img = bright_mask.astype(np.uint8) * 255
    isolated_bright = np.where(bright_mask, gray_uint8, 0).astype(np.uint8)
    print(f"Bright pixels (>{thresh}): {bright_count} ({bright_pct:.2f}%)")

    # 2. Histogram & Exposure Analysis
    hist, bin_edges = np.histogram(gray_uint8, bins=256, range=(0, 256))
    dark_share = np.sum(hist[:51]) / total_pixels
    bright_share = np.sum(hist[205:]) / total_pixels

    if dark_share > 0.50:
        exposure_status = "Underexposed"
    elif bright_share > 0.50:
        exposure_status = "Overexposed"
    else:
        exposure_status = "Balanced exposure"

    print(
        f"Exposure: {exposure_status} "
        f"(Dark 0-50: {dark_share * 100:.1f}%, Bright 205-255: {bright_share * 100:.1f}%)"
    )

    # 3. Spatial Gradients & Edge Magnitude
    grad_y, grad_x = np.gradient(gray_float)
    edge_vis = np.clip(np.hypot(grad_x, grad_y), 0, 255).astype(np.uint8)

    # 4. Box Blur & Detail Layer via Sliding Windows
    pad_blur = blur_size // 2
    padded_blur = np.pad(gray_float, pad_width=pad_blur, mode="edge")
    box_blur = sliding_window_view(padded_blur, (blur_size, blur_size)).mean(
        axis=(-2, -1)
    ).astype(np.uint8)

    detail_layer = np.clip(
        gray_uint8.astype(np.int16) - box_blur.astype(np.int16) + 128,
        0,
        255,
    ).astype(np.uint8)

    # 5. Centre Region of Interest (ROI) Crop
    roi = gray_uint8[h // 4 : 3 * h // 4, w // 4 : 3 * w // 4]
    print(f"Centre ROI shape: {roi.shape} | Mean: {roi.mean():.1f} | Std: {roi.std():.1f}")

    # 6. Local Contrast Normalization
    pad_loc = local_size // 2
    padded_loc = np.pad(gray_float, pad_width=pad_loc, mode="edge")
    loc_windows = sliding_window_view(padded_loc, (local_size, local_size))
    local_mean = loc_windows.mean(axis=(-2, -1))
    local_std = loc_windows.std(axis=(-2, -1))

    local_norm = (gray_float - local_mean) / (local_std + 1e-5)
    local_contrast = np.clip(local_norm * 40.0 + 128.0, 0, 255).astype(np.uint8)
    print(f"Mean local std ({local_size}x{local_size}): {local_std.mean():.2f}")

    # 7. Grayscale Quantization
    step = 256.0 / levels
    quantized = np.clip(np.floor(gray_float / step) * step, 0, 255).astype(np.uint8)
    unique_levels = np.unique(quantized)
    print(f"Quantized levels ({len(unique_levels)}): {unique_levels}")

    # 8. Save Output Images
    prefix = Path(filename).stem
    saved_arrays = {
        f"{prefix}_mask.png": binary_mask_img,
        f"{prefix}_bright.png": isolated_bright,
        f"{prefix}_edges.png": edge_vis,
        f"{prefix}_blur{blur_size}x{blur_size}.png": box_blur,
        f"{prefix}_detail.png": detail_layer,
        f"{prefix}_roi.png": roi,
        f"{prefix}_local_contrast.png": local_contrast,
        f"{prefix}_quantized{levels}.png": quantized,
    }

    saved_paths: dict[str, Path] = {}
    for out_name, arr in saved_arrays.items():
        out_path = output_dir / out_name
        Image.fromarray(arr).save(out_path)
        saved_paths[out_name] = out_path

    print("Saved outputs in:", output_dir.resolve())
    print(", ".join(saved_paths.keys()), "\n")

    # 9. Visual Summary Grid
    if show_plot:
        fig, axes = plt.subplots(3, 3, figsize=(13, 12))
        panels = [
            (gray_uint8, "Grayscale Original"),
            (isolated_bright, f"Bright (>{thresh}): {bright_pct:.1f}%"),
            (edge_vis, "Gradient Edges"),
            (box_blur, f"{blur_size}x{blur_size} Box Blur"),
            (detail_layer, "Detail Layer"),
            (roi, f"Centre ROI {roi.shape}"),
            (local_contrast, f"Local Contrast ({local_size}x{local_size})"),
            (quantized, f"Quantized ({levels} Levels)"),
        ]

        for ax, (img_view, title) in zip(axes.flat[:-1], panels):
            ax.imshow(img_view, cmap="gray", vmin=0, vmax=255)
            ax.set_title(title)
            ax.axis("off")

        hist_ax = axes.flat[-1]
        hist_ax.plot(bin_edges[:-1], hist, color="black")
        hist_ax.axvline(thresh, color="red", linestyle="--", label=f"Thresh ({thresh})")
        hist_ax.set_title(f"Histogram ({exposure_status})")
        hist_ax.set_xlabel("Intensity (0–255)")
        hist_ax.set_ylabel("Count")
        hist_ax.legend()

        plt.tight_layout()
        plt.show()

    return saved_paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Grayscale NumPy image processing pipeline."
    )
    parser.add_argument(
        "images",
        nargs="*",
        help="Path(s) to input image file(s). If omitted in Colab, opens upload dialog.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="outputs",
        help="Directory to save generated PNG images (default: outputs)",
    )
    parser.add_argument(
        "--thresh",
        type=int,
        default=180,
        help="Brightness threshold from 0 to 255 (default: 180)",
    )
    parser.add_argument(
        "--blur-size",
        type=int,
        default=5,
        help="Odd kernel size for box blur (default: 5)",
    )
    parser.add_argument(
        "--local-size",
        type=int,
        default=9,
        help="Odd window size for local contrast normalization (default: 9)",
    )
    parser.add_argument(
        "--levels",
        type=int,
        default=8,
        help="Number of grayscale quantization levels (default: 8)",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Skip displaying the Matplotlib figure window",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.output_dir)
    show_plot = not args.no_plot

    if args.images:
        for img_path_str in args.images:
            img_path = Path(img_path_str)
            if not img_path.is_file():
                print(f"Skipping missing file: {img_path}")
                continue
            process_grayscale_image(
                filename=img_path.name,
                content=img_path.read_bytes(),
                output_dir=out_dir,
                thresh=args.thresh,
                blur_size=args.blur_size,
                local_size=args.local_size,
                levels=args.levels,
                show_plot=show_plot,
            )
    else:
        try:
            from google.colab import files  # type: ignore
        except ImportError:
            print("Usage: python app.py <image1.jpg> [image2.png] [--no-plot]")
            return

        uploaded = files.upload()
        for fname, file_bytes in uploaded.items():
            process_grayscale_image(
                filename=fname,
                content=file_bytes,
                output_dir=out_dir,
                thresh=args.thresh,
                blur_size=args.blur_size,
                local_size=args.local_size,
                levels=args.levels,
                show_plot=show_plot,
            )


if __name__ == "__main__":
    main()
