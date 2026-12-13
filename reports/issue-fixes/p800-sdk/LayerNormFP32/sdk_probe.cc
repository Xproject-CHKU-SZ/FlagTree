// Direct XDNN call. All buffers that cross the C interface are on the host.
#include <cstdint>
#include <cstdio>
#include <xpu/runtime.h>
#include <xpu/xdnn.h>

namespace api = baidu::xpu::api;

namespace {
struct Buffer {
    void *storage = nullptr;
    float *data() const { return static_cast<float *>(storage); }
    ~Buffer() {
        if (storage) xpu_free(storage);
    }
};

struct Context {
    api::Context *ctx = api::create_context();
    ~Context() {
        if (ctx) api::destroy_context(ctx);
    }
};
}  // namespace

#define CHECK(expr) do {                                           \
    const int error = (expr);                                      \
    if (error != 0) {                                              \
        std::fprintf(stderr, "%s returned %d\n", #expr, error);     \
        return error;                                              \
    }                                                              \
} while (0)

extern "C" int run_layer_norm(int device, int rows, int cols, float epsilon,
                              const float *input, const float *scale, const float *bias,
                              float *output, float *mean, float *statistics, bool is_rstd) {
    CHECK(xpu_set_device(device));
    Context context;
    if (!context.ctx) return -1;
    context.ctx->set_stream(nullptr, false);
    if (context.ctx->get_stream() != nullptr) return -2;
    const size_t row_bytes = sizeof(float) * cols;
    const size_t matrix_bytes = row_bytes * rows;
    const size_t stats_bytes = sizeof(float) * rows;
    Buffer x, w, b, y, mu, stats;
    CHECK(xpu_malloc(&x.storage, matrix_bytes));
    CHECK(xpu_malloc(&w.storage, row_bytes));
    CHECK(xpu_malloc(&b.storage, row_bytes));
    CHECK(xpu_malloc(&y.storage, matrix_bytes));
    CHECK(xpu_malloc(&mu.storage, stats_bytes));
    CHECK(xpu_malloc(&stats.storage, stats_bytes));
    CHECK(xpu_memcpy(x.data(), input, matrix_bytes, XPU_HOST_TO_DEVICE));
    CHECK(xpu_memcpy(w.data(), scale, row_bytes, XPU_HOST_TO_DEVICE));
    CHECK(xpu_memcpy(b.data(), bias, row_bytes, XPU_HOST_TO_DEVICE));
    CHECK((api::layer_norm<float, float>(context.ctx, x.data(), y.data(), rows, cols,
                                         epsilon, w.data(), b.data(), mu.data(),
                                         stats.data(), is_rstd)));
    CHECK(xpu_wait(context.ctx->get_stream()));
    CHECK(xpu_memcpy(output, y.data(), matrix_bytes, XPU_DEVICE_TO_HOST));
    CHECK(xpu_memcpy(mean, mu.data(), stats_bytes, XPU_DEVICE_TO_HOST));
    CHECK(xpu_memcpy(statistics, stats.data(), stats_bytes, XPU_DEVICE_TO_HOST));
    return 0;
}
