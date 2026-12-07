"""Source gates for Vulkan descriptor-set lifetime and bind coverage.

Observed (2026-12-07): a player hit VK_ERROR_DEVICE_LOST in the vk renderer's
upload submit while joining a server. Under the Khronos validation layer the
same renderer restart (RE_Shutdown(0) -> R_Init on every map load) wrote to a
descriptor set freed by vkResetDescriptorPool (VUID-VkWriteDescriptorSet-
dstSet-00320, "depth fade descriptor"), and the first draws of a frame bound
sets 0..1 for pipelines that read set 2 (VUID-vkCmdDrawIndexed-None-08600).

These gates keep both fixes in place:
- every set vk_init_descriptors() allocates from vk.descriptor_pool is cleared
  right after the pool reset in vk_release_resources(), in renderervk and
  rendererrtx;
- renderervk widens a descriptor bind to the whole layout until every set has
  been bound in the command buffer, and re-arms that after vk_bloom().
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RENDERERS = ("renderervk", "rendererrtx")


def normalized_text(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8").replace("\r\n", "\n")


def function_body(source: str, signature: str) -> str:
    begin = source.index(signature)
    brace = source.index("{", begin)
    depth = 0
    for index in range(brace, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[brace : index + 1]
    raise AssertionError(f"unterminated function: {signature}")


def pooled_set_targets(init_body: str) -> set[str]:
    targets = set()
    for match in re.finditer(
        r"qvkAllocateDescriptorSets\(\s*vk\.device,\s*&alloc,\s*&([^)\s]+)\s*\)",
        init_body,
    ):
        target = match.group(1)
        # loop-indexed arrays are cleared element by element in a loop
        target = re.sub(r"\[\s*i\s*\]", "[i]", target)
        targets.add(target)
    return targets


class VulkanDescriptorLifetimeSourceTests(unittest.TestCase):
    def test_pool_reset_forgets_every_pooled_descriptor_set(self) -> None:
        for renderer in RENDERERS:
            with self.subTest(renderer=renderer):
                source = normalized_text(f"code/{renderer}/vk.c")
                init_body = function_body(source, "void vk_init_descriptors( void )")
                forget_body = function_body(
                    source, "static void vk_forget_pooled_descriptor_sets( void )"
                )
                targets = pooled_set_targets(init_body)
                self.assertGreater(len(targets), 10, "allocation scan found too few sets")
                for target in sorted(targets):
                    self.assertIn(
                        f"{target} = VK_NULL_HANDLE;",
                        forget_body,
                        f"{target} survives a descriptor pool reset",
                    )

                release_signature = (
                    "void vk_release_resources( refShutdownCode_t code )"
                    if renderer == "rendererrtx"
                    else "void vk_release_resources( void )"
                )
                release_body = function_body(source, release_signature)
                self.assertRegex(
                    release_body,
                    r"qvkResetDescriptorPool\( vk\.device, vk\.descriptor_pool, 0 \) \);\n"
                    r"\tvk_forget_pooled_descriptor_sets\(\);",
                )

    def test_attachment_updates_skip_null_shadow_and_depth_sets(self) -> None:
        # The early vk_update_attachment_descriptors() call in renderervk's
        # vk_init_descriptors() relies on these guards seeing NULL handles.
        # rendererrtx routes the shadow sets through its own helper and is
        # covered by the pool-reset gate above.
        for renderer, names in (
            ("renderervk", ("depth_fade", "dlight_shadow", "spot_shadow", "csm_shadow")),
        ):
            source = normalized_text(f"code/{renderer}/vk.c")
            update_body = function_body(source, "void vk_update_attachment_descriptors( void )")
            for name in names:
                with self.subTest(renderer=renderer, descriptor=name):
                    self.assertIn(f"vk.{name}_descriptor", update_body)
                    self.assertRegex(
                        update_body,
                        rf"if \( [^\n]*vk\.{name}_descriptor[^\n]*\)",
                    )

    def test_first_bind_covers_the_whole_main_layout(self) -> None:
        source = normalized_text("code/renderervk/vk.c")
        header = normalized_text("code/renderervk/vk.h")
        self.assertIn("qboolean\t\tall_bound;", header)

        bind_body = function_body(source, "void vk_bind_descriptor_sets( void )")
        widen = bind_body.index("if ( !vk.cmd->descriptor_set.all_bound ) {")
        self.assertLess(widen, bind_body.index("offset_count = 0;"))
        # The widening runs before the nothing-dirty early return, so a layout
        # disturbed by another pass is rebound even when no set changed.
        self.assertLess(widen, bind_body.index("} else if ( start == ~0U ) {"))
        self.assertIn("end = last;", bind_body[widen:])
        self.assertIn(
            "if ( start == VK_DESC_UNIFORM && end == last ) {\n"
            "\t\tvk.cmd->descriptor_set.all_bound = qtrue;",
            bind_body,
        )

        # The per-frame arena reset zeroes the struct, so each command buffer
        # starts with all_bound false.
        arena = function_body(source, "static void vk_reset_frame_resource_arena( vk_tess_t *frame )")
        self.assertIn("Com_Memset( &frame->descriptor_set, 0, sizeof( frame->descriptor_set ) );", arena)

    def test_bloom_calls_rearm_the_full_bind(self) -> None:
        backend = normalized_text("code/renderervk/tr_backend.c")
        calls = backend.count("vk_bloom();")
        self.assertGreater(calls, 0)
        self.assertEqual(calls, backend.count("vk_bloom();\n\t\tvk_invalidate_main_layout();"))


if __name__ == "__main__":
    unittest.main()
