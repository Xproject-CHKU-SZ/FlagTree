// Test-process adapter for the pinned xBLAS / xpurtc pair, Linux x86-64 only.
// Never install this library. Source and launch arguments belong to the caller.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <string>

extern "C" unsigned char* SHA256(const unsigned char*, size_t, unsigned char*);

namespace {
constexpr auto add = "_ZN6xpurtc14CompileContext10add_sourceENSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEENS_10SourceKindES6_";
constexpr auto launch = "_ZN6xpurtc13launch_kernelEPKvjmiiPvS1_jbPKcm";
thread_local bool patched = false;

void* sdk(const char* symbol) {
    static void* handle = dlopen("libxpujitc.so", RTLD_NOW | RTLD_NOLOAD);
    void* fn = handle ? dlsym(handle, symbol) : nullptr;
    if (!fn) std::_Exit(74);
    return fn;
}

std::string sha(const std::string& s) {
    unsigned char digest[32];
    if (!SHA256(reinterpret_cast<const unsigned char*>(s.data()), s.size(), digest)) std::_Exit(73);
    char hex[65];
    for (size_t i = 0; i < 32; ++i) std::snprintf(hex + 2*i, 3, "%02x", digest[i]);
    return hex;
}

bool complete(std::string& src) {
    if (src.size() != 2815801 && src.size() != 2815813) return false;
    const auto before = sha(src);
    const char* after;
    if (before == "49fb83197fb8651b741eb162325ee41dbff16934f02fcb5b1aec883c8e1781fd")
        after = "a51c904d413fc681fb3c2897e3431e8a21701059c7236a1584378c785250bec9";
    else if (before == "ab7662cbffb773b8a3de4449e5a45ab275c0e3f139548af62fc0461556406f75")
        after = "123eeb635bcd8a4028e7ec796de6b2f3282fb0a555c4bc89ca0473f68325645f";
    else return false;

    // Match the five-argument launcher. The first argument already owns the axis.
    constexpr char from[] = "bmm::algo2::L1inArgs<Args> l1in_sram_args,\n        OneLoop loop_axis) {";
    constexpr char to[] = "bmm::algo2::L1inArgs<Args> l1in_sram_args) {\n"
                          "    const OneLoop loop_axis = mm_args_base.one_loop_axis();";
    const auto pos = src.find(from);
    if (pos == src.npos) std::_Exit(75);
    src.replace(pos, sizeof(from) - 1, to);
    if (sha(src) != after) std::_Exit(75);
    std::fprintf(stderr, "M75 JIT %s -> %s\n", before.c_str(), after);
    return true;
}
}  // namespace

// The SDK uses an indirect result slot before 'this' and indirectly passed strings.
// Preserve the opaque result slot and the caller's original string ownership.
extern "C" void* submit(void*, void*, std::string*, unsigned, std::string*)
    asm("_ZN6xpurtc14CompileContext10add_sourceENSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEENS_10SourceKindES6_");
extern "C" void* submit(void* out, void* ctx, std::string* src, unsigned k, std::string* label) {
    static auto forward = reinterpret_cast<decltype(&submit)>(sdk(add));
    if (k == 1 && src && complete(*src)) patched = true;
    return forward(out, ctx, src, k, label);
}

namespace xpurtc {
int launch_kernel(const void* data, unsigned size, unsigned long tag, int blocks, int threads,
                  void* stream, const void* args, unsigned bytes, bool mode,
                  const char* label, unsigned long flags) {
    static auto forward = reinterpret_cast<decltype(&launch_kernel)>(sdk(launch));
    if (patched) {
        if (!args || bytes != 472) std::_Exit(76);
        int32_t axis, counts[3];
        const auto* buf = static_cast<const char*>(args);
        std::memcpy(&axis, buf + 140, sizeof(axis));
        std::memcpy(counts, buf + 248 + 13*4, sizeof(counts));
        std::fprintf(stderr, "M75 launch bytes=%u axis=%d blocks=%d,%d,%d\n",
                     bytes, axis, counts[0], counts[1], counts[2]);
        patched = false;
        if (axis < 0 || axis > 2 || counts[axis] <= 1) std::_Exit(77);
        for (int i = 0; i != 3; ++i)
            if (i != axis && counts[i] != 1) std::_Exit(78);
    }
    return forward(data, size, tag, blocks, threads, stream, args, bytes, mode, label, flags);
}
}  // namespace xpurtc
