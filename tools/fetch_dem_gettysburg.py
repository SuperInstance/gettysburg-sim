#!/usr/bin/env python3
"""Fetch the Gettysburg DEM for the simulation bounding box.

Pattern follows ~/foundry/fetch_dem.py (proven on the Thor), upgraded:
USGS 3DEP 1 arc-second GeoTIFF (n40w078) is the preferred source;
the AWS skadi SRTM tile N39W078 is the labelled fallback.

Simulation bbox (research report S1.1, derived recommendation):
  lat 39.75..39.88, lon -77.29..-77.17

Outputs (into <outdir>):
  heights.bin   float32 LE, NZ rows (N->S) x NX cols (W->E), metres ASL
  heightmap.png 16-bit greyscale PNG of the same grid (human-inspectable)
  meta.json     grid geometry, source, resolution, named features with
                world-metre coordinates and DEM-sampled elevations
"""
import gzip
import json
import math
import os
import struct
import subprocess
import sys
import urllib.request

LAT_MIN, LAT_MAX = 39.75, 39.88
LON_MIN, LON_MAX = -77.29, -77.17
NX, NZ = 512, 512

TIFF_URL = ("https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1/"
            "TIFF/current/n40w078/USGS_1_n40w078.tif")
SKADI_URL = "https://s3.amazonaws.com/elevation-tiles-prod/skadi/N39/N39W078.hgt.gz"

FEATURES = [
    ("Cemetery Hill",        39.8220, -77.2297),
    ("Cemetery Ridge",       39.8060, -77.2328),
    ("Little Round Top",     39.7920, -77.2364),
    ("Big Round Top",        39.7862, -77.2394),
    ("Seminary Ridge",       39.8160, -77.2465),
    ("Devil's Den",          39.7913, -77.2424),
    ("The Peach Orchard",    39.7993, -77.2497),
    ("Plum Run",             39.7948, -77.2398),
    # Pitzer's Woods: the position is the game's own, from data/tiles.json
    # (room gb/room/pitzers-woods, "Barksdale's jump-off"), and the elevation is
    # computed the same way as every other feature: the grid max within 100 m.
    ("Pitzer's Woods",      39.8055, -77.2525),
]


def download(url, path):
    print("downloading", url)
    req = urllib.request.Request(url, headers={"User-Agent": "thor-gettysburg/1.0"})
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)


def sample_bilinear(grid, nx, nz, fx, fy):
    x0 = max(0, min(nx - 2, int(fx))); y0 = max(0, min(nz - 2, int(fy)))
    tx = max(0.0, min(1.0, fx - x0)); ty = max(0.0, min(1.0, fy - y0))
    a = grid[y0 * nx + x0]; b = grid[y0 * nx + x0 + 1]
    c = grid[(y0 + 1) * nx + x0]; d = grid[(y0 + 1) * nx + x0 + 1]
    return a * (1 - tx) * (1 - ty) + b * tx * (1 - ty) + c * (1 - tx) * ty + d * tx * ty


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "data"
    workdir = sys.argv[2] if len(sys.argv) > 2 else "/tmp/gettysburg-dem"
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(workdir, exist_ok=True)

    grid = None
    source = None
    native_res_m = None

    # --- Preferred: USGS 3DEP 1 m DEM (lidar), PA_17County_D24 ----------
    # Added 2026-12-28 under Duet R5 test D2: the 30 m product averages
    # Big Round Top's summit cone (grid max 774 ft vs the dossier's
    # 785-793 ft). The 1 m tiles, block-averaged onto this grid, read
    # 779 ft there and put Little Round Top and Cemetery Hill inside
    # their dossier ranges. Requires rasterio; any failure falls
    # through to the 1 arc-second path below.
    try:
        import rasterio
        from rasterio.merge import merge as rio_merge
        from rasterio.windows import from_bounds
        from rasterio.enums import Resampling
        from rasterio.warp import transform_bounds
        tiles = []
        for t in ("x30y441", "x30y442", "x31y441", "x31y442"):
            p = os.path.join(workdir, "USGS_1M_18_%s_PA_17County_D24.tif" % t)
            if not os.path.exists(p):
                download("https://prd-tnm.s3.amazonaws.com/StagedProducts/"
                         "Elevation/1m/Projects/PA_17County_D24/TIFF/"
                         "USGS_1M_18_%s_PA_17County_D24.tif" % t, p)
            tiles.append(p)
        srcs = [rasterio.open(p) for p in tiles]
        mosaic, mtrans = rio_merge(srcs)
        mpath = os.path.join(workdir, "mosaic_1m.tif")
        prof = srcs[0].profile.copy()
        prof.update(height=mosaic.shape[1], width=mosaic.shape[2],
                    transform=mtrans, count=1)
        with rasterio.open(mpath, "w", **prof) as dst:
            dst.write(mosaic[0], 1)
        with rasterio.open(mpath) as ds:
            b = transform_bounds("EPSG:4326", ds.crs, LON_MIN, LAT_MIN,
                                 LON_MAX, LAT_MAX)
            win = from_bounds(*b, ds.transform)
            arr = ds.read(1, window=win, out_shape=(NZ, NX),
                          resampling=Resampling.average)
            nod = ds.nodata
        grid = []
        for row in arr:
            for v in row:
                fv = float(v)
                if nod is not None and fv == nod:
                    fv = 0.0
                grid.append(fv)
        source = ("USGS 3DEP 1 m DEM (PA_17County_D24, four tiles "
                  "x30y441/x30y442/x31y441/x31y442), mosaicked and "
                  "block-averaged onto the grid")
        native_res_m = 1.0
        print("3DEP 1m OK")
    except Exception as e:
        print("3DEP 1m failed (%s); falling back to 1 arc-second" % e)
        grid = None

    if grid is None:
        # --- Fallback: USGS 3DEP 1 arc-second TIFF --------------------------
        tif = os.path.join(workdir, "USGS_1_n40w078.tif")
        crop = os.path.join(workdir, "crop.tif")
        try:
            if not os.path.exists(tif):
                download(TIFF_URL, tif)
            subprocess.run(
                ["gdal_translate", "-q", "-projwin", str(LON_MIN), str(LAT_MAX),
                 str(LON_MAX), str(LAT_MIN), "-outsize", str(NX), str(NZ),
                 "-of", "GTiff", tif, crop], check=True)
            from osgeo import gdal
            ds = gdal.Open(crop)
            band = ds.GetRasterBand(1)
            nodata = band.GetNoDataValue()
            vals = band.ReadAsArray()
            grid = []
            for row in vals:
                for v in row:
                    fv = float(v)
                    if nodata is not None and fv == nodata:
                        fv = 0.0
                    grid.append(fv)
            source = "USGS 3DEP 1 arc-second DEM (n40w078 GeoTIFF), via gdal_translate -projwin crop"
            native_res_m = 30.0
            print("3DEP OK")
        except Exception as e:
            print("3DEP failed (%s); falling back to SRTM skadi" % e)
            grid = None

    # --- Fallback: AWS skadi SRTM (the foundry pattern) ------------------
    if grid is None:
        hgt = os.path.join(workdir, "N39W078.hgt")
        if not os.path.exists(hgt):
            gz = hgt + ".gz"
            download(SKADI_URL, gz)
            with gzip.open(gz, "rb") as g, open(hgt, "wb") as f:
                f.write(g.read())
            os.remove(gz)
        data = open(hgt, "rb").read()
        T = 3601
        vals = struct.unpack(">%dh" % (T * T), data)

        def elev(lat, lon):
            y = int((40.0 - lat) * (T - 1))
            x = int((lon + 78.0) * (T - 1))
            return vals[y * T + x]

        grid = []
        for j in range(NZ):                      # j: N -> S rows
            lat = LAT_MAX - (LAT_MAX - LAT_MIN) * (j / (NZ - 1))
            for i in range(NX):                  # i: W -> E cols
                lon = LON_MIN + (LON_MAX - LON_MIN) * (i / (NX - 1))
                e = elev(lat, lon)
                if e < -500 or e > 9000:
                    e = 0
                grid.append(float(e))
        source = "FALLBACK: SRTM 1 arc-second via AWS terrain tiles (skadi N39W078.hgt)"
        native_res_m = 30.0
        print("SRTM fallback OK")

    # Artefact fill: cells below 100 m are tile voids, not ground (the
    # battlefield's lowest real ground is ~100 m). Fill them by iterative
    # neighbour-mean diffusion from the patch boundary inward — a single
    # pass leaves an interior void filled with its own values.
    for _ in range(4 * max(NX, NZ)):
        holes = [k for k, v in enumerate(grid) if v < 100.0]
        if not holes:
            break
        new = list(grid)
        for k in holes:
            j, i = divmod(k, NX)
            vals = []
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    jj, ii = j + dj, i + di
                    if 0 <= jj < NZ and 0 <= ii < NX:
                        v = grid[jj * NX + ii]
                        if v >= 100.0:
                            vals.append(v)
            if vals:
                new[k] = sum(vals) / len(vals)
        grid = new

    lo = min(v for v in grid if v > 0)
    hi = max(grid)

    # Metre geometry (equirectangular about bbox centre)
    lat_c = math.radians((LAT_MIN + LAT_MAX) / 2.0)
    m_per_deg_lat = 111132.92 - 559.82 * math.cos(2 * lat_c) + 1.175 * math.cos(4 * lat_c)
    m_per_deg_lon = 111412.84 * math.cos(lat_c) - 93.5 * math.cos(3 * lat_c)
    size_x = (LON_MAX - LON_MIN) * m_per_deg_lon
    size_z = (LAT_MAX - LAT_MIN) * m_per_deg_lat

    feats = []
    cell_x = size_x / (NX - 1)
    cell_z = size_z / (NZ - 1)
    for name, flat, flon in FEATURES:
        fx = (flon - LON_MIN) / (LON_MAX - LON_MIN) * (NX - 1)
        fy = (LAT_MAX - flat) / (LAT_MAX - LAT_MIN) * (NZ - 1)
        # Feature elevation = grid max within 100 m of the mapped point
        # (the D2 method, 2026-12-28). The previous bilinear point sample
        # understated Big Round Top by 25 ft against the grid's own max.
        best = -1.0
        for j in range(NZ):
            for i in range(NX):
                if (i - fx) ** 2 * cell_x ** 2 + (j - fy) ** 2 * cell_z ** 2 <= 100.0 ** 2:
                    best = max(best, grid[j * NX + i])
        feats.append({
            "name": name, "lat": flat, "lon": flon,
            "x_m": (flon - LON_MIN) * m_per_deg_lon,
            "z_m": (LAT_MAX - flat) * m_per_deg_lat,
            "elev_m": round(best, 1),
        })

    with open(os.path.join(outdir, "heights.bin"), "wb") as f:
        f.write(struct.pack("<%df" % len(grid), *grid))

    from PIL import Image
    img = Image.new("I;16", (NX, NZ))
    px = []
    for v in grid:
        t = (v - lo) / (hi - lo) if hi > lo else 0.0
        px.append(int(t * 65535))
    img.putdata(px)
    img.save(os.path.join(outdir, "heightmap.png"))

    meta = {
        "nx": NX, "nz": NZ,
        "lat_min": LAT_MIN, "lat_max": LAT_MAX,
        "lon_min": LON_MIN, "lon_max": LON_MAX,
        "size_x_m": round(size_x, 1), "size_z_m": round(size_z, 1),
        "m_per_deg_lat": round(m_per_deg_lat, 2),
        "m_per_deg_lon": round(m_per_deg_lon, 2),
        "elev_min_m": round(lo, 1), "elev_max_m": round(hi, 1),
        "grid_spacing_x_m": round(size_x / (NX - 1), 2),
        "grid_spacing_z_m": round(size_z / (NZ - 1), 2),
        "source": source,
        "native_resolution_m": native_res_m,
        "feature_elev_method": ("grid max within 100 m of the mapped point "
                                "(the D2 method)"),
        "features": feats,
    }
    with open(os.path.join(outdir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(json.dumps({k: meta[k] for k in ("size_x_m", "size_z_m", "elev_min_m", "elev_max_m", "source")}, indent=1))
    for ft in feats:
        print("  %-18s elev %.1f m" % (ft["name"], ft["elev_m"]))


if __name__ == "__main__":
    main()
