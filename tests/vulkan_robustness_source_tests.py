"""Source gates for the Vulkan renderer robustness round (2026-12-07).

Observed under the Khronos validation layer (x64 client, headless, campgrounds
freeze tag, lostworld and toxicity FFA, with heavy, low-end and supersampled
settings) and by reading the failure paths:

- a list drained mid-frame (no RC_DRAW_BUFFER) recorded into a command buffer
  that was not recording, and a flush re-waited the acquire semaphore it had
  already consumed, or presented with no render-finished signal pending;
- a positive vkAcquireNextImageKHR result (VK_TIMEOUT) was treated as an
  acquired image;
- attachment layout barriers did not make the LOAD read of main_load visible
  (SYNC-HAZARD-READ-AFTER-WRITE);
- with every feature on the attachment memory pool overflowed (24 slots,
  26 needed): vid_restart with heavy settings was fatal;
- every generated fragment shader reads texFactors from the set 0 uniform,
  but the sky box draws first in a frame without one, so set 0 was unbound
  (VUID-vkCmdDrawIndexed-None-08600);
- post-process passes push constants through their own layout and left the
  main layout's MVP undefined (VUID-vkCmdDrawIndexed-maintenance4-08602);
- the main layout has 4 sets on devices limited to 4, but binds widened to 5;
- an ERR_DROP inside a frame left frame_count set, so the next frame appended
  to and submitted a command buffer that referenced released resources;
- re-creating a live image (cinematic, WebUI resize) destroyed it under frames
  still in flight;
- a swapchain re-created during a live resize kept window-sized framebuffers,
  a zero-extent (minimized) surface made the restart fatal, swapchain handles
  were destroyed twice on the error path, and a swapchain with more than
  MAX_SWAPCHAIN_IMAGES images was silently truncated;
- the colour-grade LUT image pointers outlived the hunk across map loads;
- an r_textureMode change destroyed every sampler but rewrote only the
  mipmapped images' descriptors.

These gates keep the fixes in place in renderervk (and the attachment pool
size in rendererrtx, which shares that structure).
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


def ordered(test: unittest.TestCase, body: str, *needles: str) -> None:
    position = -1
    for needle in needles:
        found = body.find(needle, position + 1)
        test.assertNotEqual(found, -1, f"missing or out of order: {needle!r}")
        position = found


class VulkanRobustnessSourceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.vk = normalized_text("code/renderervk/vk.c")
        self.vk_h = normalized_text("code/renderervk/vk.h")
        self.backend = normalized_text("code/renderervk/tr_backend.c")

    def test_attachment_pool_fits_every_attachment(self) -> None:
        call = re.compile(r"\bcreate_\w*attachment\s*\(")
        for renderer in RENDERERS:
            with self.subTest(renderer=renderer):
                source = normalized_text(f"code/{renderer}/vk.c")
                header = normalized_text(f"code/{renderer}/vk.h")
                body = function_body(source, "static void vk_create_attachments( void )")
                loop_head = "for ( i = 1; i < ARRAY_LEN( vk.bloom_image ); i += 2 ) {"
                loop = body[body.index(loop_head) :]
                loop = loop[: loop.index("\n\t\t\t}\n") ]
                singles = len(call.findall(body)) - len(call.findall(loop))
                self.assertEqual(2, len(call.findall(loop)), "bloom blur pair changed")
                self.assertIn("vk_create_menu_blur_attachments( usage );", body)
                self.assertIn("VkImage bloom_image[1+VK_NUM_BLOOM_PASSES*2];", header)

                define = re.search(r"#define MAX_ATTACHMENTS_IN_POOL \(([^)]*)\)", header)
                self.assertIsNotNone(define)
                terms = define.group(1).split("+")
                literals = sum(int(term) for term in terms if term.strip().isdigit())
                self.assertIn("VK_NUM_BLOOM_PASSES*2", terms)
                self.assertIn("VK_NUM_MENU_BLUR_IMAGES", terms)
                # the single-call attachments include bloom_image[0]; the loop
                # creates the other VK_NUM_BLOOM_PASSES*2
                self.assertGreaterEqual(literals, singles, "attachment pool too small")

                menu = function_body(source, "static void vk_create_menu_blur_attachments( VkImageUsageFlags usage )")
                self.assertIn("for ( i = 0; i < VK_NUM_MENU_BLUR_IMAGES; i++ ) {", menu)
                self.assertEqual(1, len(call.findall(menu)))

    def test_drained_lists_record_into_a_begun_frame_and_flush(self) -> None:
        ensure = function_body(self.backend, "static void RB_EnsureFrame( void )")
        ordered(self, ensure, "if ( vk.frame_count != 0 ) {", "cmd.commandId = RC_DRAW_BUFFER;", "RB_DrawBuffer( &cmd );")
        execute = function_body(self.backend, "void RB_ExecuteRenderCommands( const void *data ) {")
        for command in ("RC_STRETCH_PIC", "RC_DRAW_SURFS", "RC_CLEARDEPTH", "RC_CLEARCOLOR"):
            self.assertIn(f"case {command}:", execute)
        self.assertGreaterEqual(execute.count("RB_EnsureFrame();"), 2)
        end = execute[execute.index("case RC_END_OF_LIST:") :]
        ordered(self, end, "if ( vk.frame_count != 0 ) {", "RB_EndSurface();", "vk_flush_frame();")

    def test_flush_and_present_track_the_acquire_and_finish_semaphores(self) -> None:
        self.assertIn("qboolean\timage_acquired_pending;", self.vk_h)
        self.assertIn("qboolean\tpresent_ready;", self.vk_h)
        finish = function_body(self.vk, "static void vk_finish_frame( qboolean presentable )")
        self.assertIn(
            "waitAcquire = ( vk.cmd->image_acquired_pending && ( presentable || !vk.fboActive ) ) ? qtrue : qfalse;",
            finish,
        )
        self.assertIn("signalFinished = presentable;", finish)
        self.assertIn("void vk_end_frame( void )\n{\n\tvk_finish_frame( qtrue );", self.vk)
        self.assertIn("void vk_flush_frame( void )\n{\n\tvk_finish_frame( qfalse );", self.vk)
        present = function_body(self.vk, "void vk_present_frame( void )")
        ordered(self, present, "if ( !vk.cmd->present_ready ) {", "qvkQueuePresentKHR(")

    def test_acquire_without_an_image_is_not_an_acquired_image(self) -> None:
        begin = function_body(self.vk, "void vk_begin_frame( void )")
        ordered(
            self,
            begin,
            "if ( res == VK_TIMEOUT || res == VK_NOT_READY ) {",
            "if ( res == VK_TIMEOUT && ++timeouts < 10 ) {",
            "} else {",
            "if ( vk.cmd->swapchain_image_index >= vk.swapchain_image_count ) {",
            "vk.cmd->swapchain_image_acquired = qtrue;",
            "vk.cmd->image_acquired_pending = qtrue;",
        )

    def test_layout_barriers_make_load_reads_visible(self) -> None:
        barrier = function_body(self.vk, "static void record_image_layout_transition(")
        new_layout = barrier[barrier.index("switch ( new_layout ) {") :]
        color = new_layout[new_layout.index("case VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL:") :]
        self.assertIn(
            "barrier.dstAccessMask = VK_ACCESS_COLOR_ATTACHMENT_READ_BIT | VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT;",
            color[: color.index("break;")],
        )
        depth = new_layout[new_layout.index("case VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL:") :]
        depth = depth[: depth.index("break;")]
        self.assertIn("VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT | VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT", depth)
        self.assertIn(
            "VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_READ_BIT | VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT",
            depth,
        )

    def test_main_layout_binds_stay_inside_its_set_count(self) -> None:
        self.assertIn(
            "vk.mainLayoutSetCount = (vk.maxBoundDescriptorSets >= VK_DESC_COUNT) ? VK_DESC_COUNT : 4;\n"
            "\t\tdesc.setLayoutCount = vk.mainLayoutSetCount;",
            self.vk,
        )
        bind = function_body(self.vk, "void vk_bind_descriptor_sets( void )")
        self.assertIn("last = ( vk.mainLayoutSetCount != 0 ? vk.mainLayoutSetCount : VK_DESC_COUNT ) - 1;", bind)
        ordered(self, bind, "if ( end > last ) {", "end = last;", "qvkCmdBindDescriptorSets(")
        # passes no longer force a rebind past the layout by hand
        self.assertNotIn("descriptor_set.end = VK_DESC_COUNT - 1;", self.vk)
        self.assertNotIn("descriptor_set.start = 0;", self.vk)

    def test_foreign_layout_passes_restore_sets_and_mvp(self) -> None:
        invalidate = function_body(self.vk, "void vk_invalidate_main_layout( void )")
        self.assertIn("vk.cmd->descriptor_set.all_bound = qfalse;", invalidate)
        self.assertIn("vk.cmd->mvp_stale = qtrue;", invalidate)

        for signature in (
            "qboolean vk_capture_liquid_scene( void )",
            "void vk_draw_world_cel_outline( void )",
            "void vk_draw_global_fog( void )",
            "qboolean vk_capture_cubemap_face( uint32_t faceIndex, uint32_t faceSize )",
            "qboolean vk_motion_blur( void )",
            "qboolean vk_draw_underwater( void )",
            "qboolean vk_menu_blur( float strength )",
            "void vk_draw_dot( uint32_t storage_offset )",
        ):
            with self.subTest(function=signature):
                self.assertIn("vk_invalidate_main_layout();", function_body(self.vk, signature))

        update = function_body(self.vk, "void vk_update_mvp( const float *m )")
        ordered(
            self,
            update,
            "qvkCmdPushConstants( vk.cmd->command_buffer, vk.pipeline_layout,",
            "Com_Memcpy( vk.cmd->mvp, push_constants, sizeof( vk.cmd->mvp ) );",
            "vk.cmd->mvp_set = qtrue;",
            "vk.cmd->mvp_stale = qfalse;",
        )
        draw = function_body(self.vk, "void vk_draw_geometry( Vk_Depth_Range depth_range, qboolean indexed )")
        ordered(
            self,
            draw,
            "vk_bind_descriptor_sets();",
            "if ( !vk.cmd->mvp_set ) {",
            "vk_update_mvp( NULL );",
            "} else if ( vk.cmd->mvp_stale ) {",
            "vk_update_mvp( vk.cmd->mvp );",
            "qvkCmdDrawIndexed(",
        )
        arena = function_body(self.vk, "static void vk_reset_frame_resource_arena( vk_tess_t *frame )")
        self.assertIn("frame->mvp_set = qfalse;", arena)

        flares = normalized_text("code/renderervk/vk_flares.c")
        self.assertNotIn("vk_reset_descriptor( i );", flares)

    def test_set_zero_is_seeded_and_the_sky_pushes_its_uniform(self) -> None:
        seed = function_body(self.vk, "static void vk_push_default_uniform( vk_tess_t *frame )")
        ordered(
            self,
            seed,
            "uniform.texFactors[0] = 1.0f;",
            "frame->descriptor_set.current[ VK_DESC_UNIFORM ] = frame->uniform_descriptor;",
            "frame->descriptor_set.offset[ VK_DESC_UNIFORM ] = offset;",
        )
        begin = function_body(self.vk, "void vk_begin_frame( void )")
        self.assertIn(
            "vk_reset_frame_resource_arena( vk.cmd );\n\tvk_push_default_uniform( vk.cmd );",
            begin,
        )
        shade = normalized_text("code/renderervk/tr_shade.c")
        image_uniform = function_body(shade, "void VK_PushImageUniform( const image_t *image )")
        ordered(self, image_uniform, "VK_ComputeTextureIntensityScale( image );", "VK_PushUniform( &imageUniform );")
        sky = normalized_text("code/renderervk/tr_sky.c")
        side = function_body(sky, "static void DrawSkySide( image_t *image, const int mins[2], const int maxs[2] )")
        ordered(self, side, "VK_PushImageUniform( image );", "vk_bind_pipeline( vk.skybox_pipeline );", "vk_draw_geometry(")

    def test_unfinished_frame_is_discarded_before_resources_are_released(self) -> None:
        discard = function_body(self.vk, "static void vk_discard_unfinished_frame( void )")
        ordered(
            self,
            discard,
            "if ( vk.frame_count == 0 || vk.cmd == NULL ) {",
            "vk_reset_command_pool_for_reuse( vk.cmd->command_pool, qfalse );",
            "vk_current_render_pass = VK_NULL_HANDLE;",
            "vk.frame_count = 0;",
        )
        release = function_body(self.vk, "void vk_release_resources( void )")
        ordered(
            self,
            release,
            "vk_wait_idle();",
            "vk_discard_unfinished_frame();",
            "qvkResetDescriptorPool(",
            "vk_forget_pooled_descriptor_sets();",
            "vk_forget_color_grade_luts();",
        )

    def test_recreating_a_live_image_waits_for_frames_in_flight(self) -> None:
        create = function_body(self.vk, "void vk_create_image( image_t *image, int width, int height, int mip_levels )")
        ordered(self, create, "if ( image->handle ) {", "vk_wait_idle();", "qvkDestroyImage(")

    def test_swapchain_extent_count_and_restart_are_robust(self) -> None:
        create = function_body(self.vk, "static void vk_create_swapchain( VkPhysicalDevice physical_device,")
        ordered(
            self,
            create,
            "VK_CHECK( qvkCreateSwapchainKHR( device, &desc, NULL, swapchain ) );",
            "vk.swapchain_extent = image_extent;",
            "if ( vk.swapchain_image_count > MAX_SWAPCHAIN_IMAGES ) {",
            "vk.swapchain_image_count = 0;",
        )
        self.assertNotIn("MIN( vk.swapchain_image_count, MAX_SWAPCHAIN_IMAGES )", self.vk)

        framebuffers = function_body(self.vk, "static void vk_create_framebuffers( void )")
        self.assertNotIn("gls.windowWidth", framebuffers)
        self.assertEqual(2, framebuffers.count("desc.width = vk_swapchain_target_width();"))
        self.assertIn("vk.renderWidth = vk_swapchain_target_width();", function_body(self.vk, "static void vk_finish_frame( qboolean presentable )"))
        for signature in ("void vk_begin_main_render_pass( void )", "void vk_begin_main_render_pass_load( void )"):
            with self.subTest(function=signature):
                self.assertIn("vk.renderWidth = vk_main_render_width();", function_body(self.vk, signature))

        destroy = function_body(self.vk, "static void vk_destroy_swapchain( void )")
        ordered(self, destroy, "qvkDestroySwapchainKHR( vk.device, vk.swapchain, NULL );", "vk.swapchain = VK_NULL_HANDLE;", "vk.swapchain_image_count = 0;")
        sync = function_body(self.vk, "static void vk_destroy_sync_primitives( void  )")
        for handle in ("vk.tess[i].image_acquired", "vk.tess[i].rendering_finished_fence"):
            self.assertIn(f"{handle} = VK_NULL_HANDLE;", sync)

        restart = function_body(self.vk, "static void vk_restart_swapchain( const char *funcname, VkResult res )")
        ordered(
            self,
            restart,
            "qvkGetPhysicalDeviceSurfaceCapabilitiesKHR(",
            "vk.swapchainRestartPending = qtrue;",
            "return;",
            "vk.swapchainRestartPending = qfalse;",
            "vk_wait_idle();",
            "vk_destroy_swapchain();",
        )
        begin = function_body(self.vk, "void vk_begin_frame( void )")
        ordered(
            self,
            begin,
            "if ( vk.swapchainRestartPending && !ri.CL_IsMinimized() ) {",
            "if ( !ri.CL_IsMinimized() && !vk.swapchainRestartPending && !vk.cmd->swapchain_image_acquired ) {",
            "if ( res == VK_ERROR_OUT_OF_DATE_KHR ) {",
            "goto _no_image;",
            "_no_image:",
        )
        self.assertNotIn("retry == qfalse", begin)

    def test_color_grade_luts_do_not_outlive_the_hunk(self) -> None:
        self.assertNotRegex(self.vk, r"\n\tstatic image_t \*(identityLut|lutImage);")
        forget = function_body(self.vk, "static void vk_forget_color_grade_luts( void )")
        for name in ("vk_identityColorGradeLut = NULL;", "vk_colorGradeLut = NULL;", "vk_colorGradeLutModificationCount = -1;"):
            self.assertIn(name, forget)

    def test_texture_mode_change_rewrites_every_image_descriptor(self) -> None:
        image = normalized_text("code/renderervk/tr_image.c")
        mode = function_body(image, "void GL_TextureMode( const char *string )")
        ordered(
            self,
            mode,
            "vk_destroy_samplers();",
            "vk_update_attachment_descriptors();",
            "for ( i = 0; i < tr.numImages; i++ ) {",
            "vk_update_descriptor_set( img, ( img->flags & IMGFLAG_MIPMAP ) ? qtrue : qfalse );",
        )


if __name__ == "__main__":
    unittest.main()
