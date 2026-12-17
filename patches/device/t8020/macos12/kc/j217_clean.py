"""原机 iPadOS 15.7 内核（xnu-8020.241.2~1 RELEASE_ARM64_T8020）与 KPloosh 启动补丁。

这一层只是基底。t7001/macos12 的 181 个硬编码地址在 t8020 上没有一个匹配（见
docs/j217/macos12.md），所以还没有拷任何 t7001 transform 过来。
"""
from core.patch import Patch


class Clean(Patch):
    id = "kc.j217_clean"
    layer = "kc"
    role = "base"
    note = "原机 15.7（19H12）t8020 内核与 KPloosh 启动补丁"

    def apply(self, ctx, art=None):
        source = ctx.derived("j217_kernel")
        raw = ctx.wk("kc.j217.raw")
        output = ctx.wk("kc.j217.clean.raw")
        ctx.tools.img4_extract(source, raw)
        ctx.tools.kplooshfinder(raw, output)
        return output
