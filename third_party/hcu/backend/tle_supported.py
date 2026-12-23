TLE_SUPPORTED_PRIMITIVES = [
    "load",
    ## TLE-Raw
    "raw.call",
    "raw.call_smem",

    ## TLE-Lite
    "range",
    "extract_tile",
    "cumsum",

    ## TLE-Struct GPU
    "gpu.alloc",
    "gpu.copy",
    "gpu.to_tensor",
    "gpu.store_tensor",
    "gpu.local_ptr",
    "gpu.set_layout",
]
