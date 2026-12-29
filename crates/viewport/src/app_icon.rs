//! Application mark (Progate 3D CAD): a hexagon nut of six faces with transparent gaps, shared by desktop, packaging and CLI.
//! Geometry and colours are supplied here without reading application environment variables.
type P = (f32, f32);

/// One face in that SVG's units: its outline, and its linear gradient from one point and
/// colour to another.
struct Face {
    outline: &'static [P],
    from: (P, [u8; 3]),
    to: (P, [u8; 3]),
}

const FACES: [Face; 6] = [
    Face {
        outline: &[(518.844, 50.395), (879.948, 258.878), (674.776, 389.084), (508.668, 293.182)],
        from: ((725.000, 110.289), [96, 226, 208]),
        to: ((603.500, 320.733), [48, 196, 178]),
    },
    Face {
        outline: &[(898.792, 291.517), (898.792, 708.483), (683.444, 595.902), (683.444, 404.098)],
        from: ((950.000, 500.000), [40, 184, 166]),
        to: ((707.000, 500.000), [24, 156, 140]),
    },
    Face {
        outline: &[(879.948, 741.122), (518.844, 949.605), (508.668, 706.818), (674.776, 610.916)],
        from: ((725.000, 889.711), [18, 132, 119]),
        to: ((603.500, 679.267), [12, 106, 96]),
    },
    Face {
        outline: &[(481.156, 949.605), (120.052, 741.122), (325.224, 610.916), (491.332, 706.818)],
        from: ((275.000, 889.711), [14, 112, 101]),
        to: ((396.500, 679.267), [10, 92, 84]),
    },
    Face {
        outline: &[(101.208, 708.483), (101.208, 291.517), (316.556, 404.098), (316.556, 595.902)],
        from: ((50.000, 500.000), [24, 150, 135]),
        to: ((293.000, 500.000), [18, 128, 115]),
    },
    Face {
        outline: &[(120.052, 258.878), (481.156, 50.395), (491.332, 293.182), (325.224, 389.084)],
        from: ((275.000, 110.289), [60, 206, 188]),
        to: ((396.500, 320.733), [36, 176, 160]),
    },
];

/// The mark's extent in SVG units: left, top, width, height.
const BOUNDS: (f32, f32, f32, f32) = (110.0, 50.0, 780.0, 900.0);

/// Render the application mark as row-major, straight-alpha RGBA pixels.
///
/// Returns an error unless `size` is in `1..=2048`; the image is `size` pixels square.
pub fn rgba(size: usize) -> Result<Vec<u8>, String> {
    if !(1..=2048).contains(&size) {
        return Err("icon size must be 1..=2048".into());
    }
    // Coverage buffer at 4x4 samples per pixel (2x2 for big sizes), averaged down at the end.
    let ss = if size > 512 { 2 } else { 4 };
    let n = size * ss;
    let mut buf = vec![[0u8; 4]; n * n];
    let (bx, by, bw, bh) = BOUNDS;
    let s = n as f32 / bh; // SVG units -> samples: the mark fills the height
    let (ox, oy) = ((n as f32 - bw * s) / 2.0 - bx * s, -by * s); // and is centred sideways
    // Fill each face's outline (even-odd spans per row, so concave outlines work) with its gradient.
    for face in &FACES {
        let v: Vec<P> = face.outline.iter().map(|p| (ox + p.0 * s, oy + p.1 * s)).collect();
        let (((fx, fy), c0), ((tx, ty), c1)) = (face.from, face.to);
        let (gx, gy) = (tx - fx, ty - fy);
        let g2 = gx * gx + gy * gy;
        let (top, bottom) = v.iter().fold((f32::MAX, f32::MIN), |(a, b), p| (a.min(p.1), b.max(p.1)));
        let mut xs = Vec::with_capacity(v.len());
        for y in ((top - 0.5).ceil() as i32).max(0)..=((bottom - 0.5).floor() as i32).min(n as i32 - 1) {
            let cy = y as f32 + 0.5;
            xs.clear();
            for i in 0..v.len() {
                let (a, b) = (v[i], v[(i + 1) % v.len()]);
                if (a.1 <= cy) != (b.1 <= cy) {
                    xs.push(a.0 + (cy - a.1) / (b.1 - a.1) * (b.0 - a.0));
                }
            }
            xs.sort_by(f32::total_cmp);
            for &[from, to] in xs.as_chunks::<2>().0 {
                for x in ((from - 0.5).ceil() as i32).max(0)..=((to - 0.5).floor() as i32).min(n as i32 - 1) {
                    // The sample's place along the gradient, in SVG units.
                    let (px, py) = ((x as f32 + 0.5 - ox) / s, (cy - oy) / s);
                    let t = (((px - fx) * gx + (py - fy) * gy) / g2).clamp(0.0, 1.0);
                    let mix = |k: usize| (f32::from(c0[k]) + (f32::from(c1[k]) - f32::from(c0[k])) * t).round() as u8;
                    buf[y as usize * n + x as usize] = [mix(0), mix(1), mix(2), 255];
                }
            }
        }
    }
    // Average each ss x ss block down to one pixel (straight alpha = covered share).
    let mut rgba = Vec::with_capacity(size * size * 4);
    for y in 0..size {
        for x in 0..size {
            let (mut sum, mut cnt) = ([0u32; 3], 0u32);
            for j in 0..ss {
                for i in 0..ss {
                    let p = buf[(y * ss + j) * n + x * ss + i];
                    if p[3] != 0 {
                        cnt += 1;
                        for k in 0..3 {
                            sum[k] += u32::from(p[k]);
                        }
                    }
                }
            }
            if cnt == 0 {
                rgba.extend_from_slice(&[0, 0, 0, 0]);
            } else {
                let a = 255 * cnt / (ss * ss) as u32;
                rgba.extend_from_slice(&[(sum[0] / cnt) as u8, (sum[1] / cnt) as u8, (sum[2] / cnt) as u8, a as u8]);
            }
        }
    }
    Ok(rgba)
}

#[cfg(test)]
mod tests {
    #[test]
    fn shared_mark_has_transparency_and_original_colors_at_window_and_package_sizes() {
        for size in [16, 24, 32, 48, 64, 128, 256] {
            let pixels = super::rgba(size).expect("valid size");
            assert_eq!(pixels.len(), size * size * 4);
            assert!(pixels.as_chunks::<4>().0.iter().any(|p| p[3] == 0));
            assert!(pixels.as_chunks::<4>().0.iter().any(|p| p[3] == 255 && p[2] > p[0]));
        }
        assert!(super::rgba(0).is_err());
        assert!(super::rgba(2049).is_err());
    }

    /// The hole and the seams between the faces are see-through, and a face is opaque.
    #[test]
    fn shared_mark_has_a_hole() {
        let size = 256;
        let pixels = super::rgba(size).expect("valid size");
        let alpha = |x: usize, y: usize| pixels.as_chunks::<4>().0[y * size + x][3];
        assert_eq!(alpha(128, 128), 0, "the hole");
        assert_eq!(alpha(32, 32), 0, "outside");
        assert_eq!(alpha(128 + 80, 128), 255, "the right face");
    }
}
