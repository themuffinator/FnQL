/*
===========================================================================
Copyright (C) 2026

This file is part of FnQL.

FnQL is free software; you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 2 of the License, or
(at your option) any later version.
===========================================================================
*/

#pragma once

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <limits>

namespace fnql_audio_voice {

// Retail QL mixes at most five simultaneous remote speakers. Keeping this
// bound avoids letting voice traffic consume the gameplay source budget.
constexpr int kMaxLanes = 5;
constexpr int kLaneSampleCapacity = 0x4000;
constexpr int kLaneReuseDelayMs = 500;

struct LaneActivity {
	int clientNum = -1;
	bool queued = false;
	int lastPacketMs = -kLaneReuseDelayMs;
};

// Retail remote-voice loudness (quakelive_steam.exe, observed in HLIL):
// - S_PaintChannels (0x004DC350) adds each voice sample multiplied by
//   (int)( s_voiceVolume * 256.0 ) straight into the paint buffer and never
//   reads s_volume for the voice lanes.
// - S_PaintChannelFrom16 (0x004DC030) adds world samples as
//   ( sample * vol * (int)( s_volume * 255 ) ) >> 8, where vol is at most the
//   127 master volume the spatializer is handed.
// A full-volume world sound therefore paints at about 126.5 * s_volume while
// voice paints at 256 * s_voiceVolume: retail voice sits about 6 dB above
// the loudest world sound and does not follow s_volume. The legacy DMA
// backend reproduces those integer scales directly.
constexpr float kRetailVoicePaintScale = 256.0f;
constexpr float kRetailWorldFullPaintScale = 127.0f * 255.0f / 256.0f;
constexpr float kRetailVoiceToWorldRatio = kRetailVoicePaintScale / kRetailWorldFullPaintScale;
constexpr float kMaxVoiceVolume = 2.0f;

// Upper bound for the OpenAL voice source gain. It only binds when s_volume
// is below roughly 0.06 (s_voiceVolume 2) or 0.03 (s_voiceVolume 1).
constexpr float kMaxVoiceSourceGain = 64.0f;

// The OpenAL backend maps a full-volume world sound to source gain 1.0 and
// applies s_volume as the listener gain. Returns the voice source gain that
// keeps retail's voice-to-world ratio and cancels the listener gain, so voice
// stays independent of s_volume as it is in retail. A zero listener gain
// silences everything in OpenAL, so a zero master gain returns 0.
inline float VoiceSourceGain( float voiceVolume, float masterGain ) {
	if ( !( voiceVolume > 0.0f ) || !( masterGain > 0.0f ) ) {
		return 0.0f;
	}
	const float clampedVoiceVolume = ( std::min )( voiceVolume, kMaxVoiceVolume );
	const float gain = kRetailVoiceToWorldRatio * clampedVoiceVolume / masterGain;
	return ( std::min )( gain, kMaxVoiceSourceGain );
}

// Fallback for OpenAL runtimes that refuse a source gain above 1.0: the
// excess gain is applied to the PCM before queueing. Retail clamps its mixed
// output to 16 bits, so saturating loud voice peaks matches what retail
// itself does with them.
inline void ScalePCM16( const short *source, short *output, int sampleCount, float gain ) {
	if ( source == nullptr || output == nullptr || sampleCount <= 0 ) {
		return;
	}
	if ( !( gain >= 0.0f ) ) {
		gain = 0.0f;
	}
	for ( int i = 0; i < sampleCount; ++i ) {
		const float scaled = static_cast<float>( source[i] ) * gain;
		const float clamped = ( std::max )( -32768.0f, ( std::min )( 32767.0f, scaled ) );
		output[i] = static_cast<short>( clamped );
	}
}

inline void ResetLane( LaneActivity &lane ) {
	lane = LaneActivity();
}

inline std::int32_t ElapsedMilliseconds( int nowMs, int thenMs ) {
	return static_cast<std::int32_t>( static_cast<std::uint32_t>( nowMs ) -
		static_cast<std::uint32_t>( thenMs ) );
}

// Prefer a speaker's existing lane, then an unassigned idle lane, then the
// oldest idle lane after the reuse grace period. Busy lanes are never stolen.
inline int SelectLane( const LaneActivity *lanes, int laneCount, int clientNum, int nowMs ) {
	if ( lanes == nullptr || laneCount <= 0 || clientNum < 0 ) {
		return -1;
	}

	for ( int i = 0; i < laneCount; ++i ) {
		if ( lanes[i].clientNum == clientNum ) {
			return i;
		}
	}

	for ( int i = 0; i < laneCount; ++i ) {
		if ( lanes[i].clientNum < 0 && !lanes[i].queued ) {
			return i;
		}
	}

	int oldest = -1;
	std::int32_t oldestAge = -1;
	for ( int i = 0; i < laneCount; ++i ) {
		const std::int32_t age = ElapsedMilliseconds( nowMs, lanes[i].lastPacketMs );
		if ( lanes[i].queued || age < kLaneReuseDelayMs ) {
			continue;
		}
		if ( oldest < 0 || age > oldestAge ) {
			oldest = i;
			oldestAge = age;
		}
	}
	return oldest;
}

inline int ResampledFrameCount( int sourceFrames, int sourceRate, int outputRate ) {
	if ( sourceFrames <= 0 || sourceRate <= 0 || outputRate <= 0 ) {
		return 0;
	}
	const std::int64_t scaled = static_cast<std::int64_t>( sourceFrames ) * outputRate;
	const std::int64_t frames = ( scaled + sourceRate - 1 ) / sourceRate;
	return static_cast<int>( ( std::min )( frames,
		static_cast<std::int64_t>( std::numeric_limits<int>::max() ) ) );
}

// Linear conversion is used only by the legacy DMA fallback. OpenAL receives
// the original packet rate and uses the runtime's higher-quality resampler.
inline int ResampleMonoPCM16( const short *source, int sourceFrames, int sourceRate,
	short *output, int outputCapacity, int outputRate ) {
	if ( source == nullptr || output == nullptr || sourceFrames <= 0 ||
		sourceRate <= 0 || outputRate <= 0 || outputCapacity <= 0 ) {
		return 0;
	}

	const int outputFrames = ( std::min )(
		ResampledFrameCount( sourceFrames, sourceRate, outputRate ), outputCapacity );
	if ( sourceRate == outputRate ) {
		std::copy_n( source, ( std::min )( sourceFrames, outputFrames ), output );
		return ( std::min )( sourceFrames, outputFrames );
	}

	for ( int i = 0; i < outputFrames; ++i ) {
		const std::int64_t numerator = static_cast<std::int64_t>( i ) * sourceRate;
		const int base = static_cast<int>( numerator / outputRate );
		const int next = ( std::min )( base + 1, sourceFrames - 1 );
		const std::int64_t remainder = numerator % outputRate;
		const std::int64_t firstWeight = outputRate - remainder;
		const std::int64_t mixed =
			static_cast<std::int64_t>( source[( std::min )( base, sourceFrames - 1 )] ) * firstWeight +
			static_cast<std::int64_t>( source[next] ) * remainder;
		output[i] = static_cast<short>( mixed / outputRate );
	}
	return outputFrames;
}

} // namespace fnql_audio_voice
