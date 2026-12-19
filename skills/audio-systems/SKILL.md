---
name: audio-systems
description: "Audio in UE 5.9 - MetaSounds, sound concurrency and voice limits, attenuation and occlusion cost, stream caching and audio memory, platform audio and compression overrides, Audio Gameplay Volumes, Audio Insights, Windows WASAPI backend. Load for \"audio\", \"sound\", \"MetaSound\", \"Sound Cue\", \"sound concurrency\", \"voice limit\", \"attenuation\", \"audio occlusion\", \"stream caching\", \"audio memory\", \"Audio Gameplay Volume\", \"Audio Insights\", \"WASAPI\", \"subtitles\", \"submix volume\"."
---

# Audio Systems (UE 5.9)

## MetaSounds
- 5.8: MetaSound Templates: C++ UStructs that rebuild a graph from exposed properties.
- 5.6: `UMetaSoundSource::OnGeneratorInstanceCreated/Destroyed` replaced by `OnGeneratorInstanceInfoCreated/Destroyed`.

## Concurrency (voice control)
- Source Buses take two Max Count slots: source plus bus.
- Volume Scale ducks older sounds; applied after Stop Quietest to avoid thrashing.
- Retrigger time rejects sounds that start too soon. Those ignore virtualization settings.
- Virtualization Mode (Sound Base) applies to sounds stopped by concurrency, priority or channel cap. Play When Silent keeps a voice; a looping sound stopped by limits restarts on realization.
- Any Play When Silent wave in a Sound Cue forces the whole cue to Play When Silent.
- Engineering tests: protect dialogue/UI with priority; stress voice stealing in combat plus streaming; watch Audio Insights virtualized sounds.

## Attenuation and occlusion
- Simple collision for occlusion is much cheaper. Complex collision fixes false occlusion on odd shapes.

## Audio memory and stream caching
- Stream Caching moves compressed audio out of USoundWave to the end of the .pak.
- Enable per platform: Cook Overrides > Use Stream Caching (labelled Experimental in the doc).
- Max Cache Size (KB) is a hard limit for compressed audio, except headers and retained/kept sounds.
- Max Cache Size 0 falls back to 32 KB. Chunk size: Max Size Per Streaming Chunk (KB).
- Multi-chunk playing sounds keep their next chunk resident. Example with 128 chunks: 32 long streams take up to 32 more, so 64 are left. Size for concurrent long streams.
- Many short sounds waste the cache with tiny chunks.
- `au.streamcaching.MinimumCacheUsage` (0-1) raises the chunk count. Set before the streaming manager starts.
- `au.streamcaching.TrimCacheWhenOverBudget` default 1. Keep it on when MinimumCacheUsage > 0 (prevents a leak).
- `Prime Sound For Playback` before an expected play. Sound Cues can be primed but fire no delegate.

## Platform audio settings
- Per platform: Audio Mixer Sample Rate, Callback Buffer Size, Number of Buffers to Enqueue.
- Sound Cue Cook Quality strips all other quality levels at cook.
- 5.8: Windows default backend switched from XAudio2 to WASAPI (`AudioMixerWasapi`). XAudio2 is opt-in fallback.

## Audio Gameplay Volumes
- Audio Gameplay Volumes: modular components on volumes or any actor; react when the listener enters/exits.
- AGV effects apply to sounds inside or outside the volume, per listener position. Proxies work without volume actors.

## Debugging
- Audio Insights: live parameters, mute/solo, virtualized sound tracking.
- Traces standalone Windows builds and networked console builds via Unreal Insights.
- Custom Audio Insights plugins: template under `Engine/Plugins/AudioInsights/Templates/`.

## Subtitles, submix volume, analysis
- 5.8: `QueueSingleSubtitle` replaces deprecated `QueueSubtitle`. `QueueSubtitlesFromAsset` queues a whole asset with timing offsets.
- Runtime submix gain: `USoundSubmix::SetSubmixOutputVolume(WorldContext, Gain)` (linear, multiplies `OutputVolume`).
- Audio Synesthesia NRT analyzers run in the editor; results are stored in the asset and read at runtime.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-the-next-generation-sound-sources-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sound-concurrency-reference-guide
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sound-attenuation-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/an-overview-of-audio-stream-caching-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/platform-audio-settings-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-gameplay-volumes-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/VirtualizationMode
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SoundSubmix?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-synesthesia-in-unreal-engine?application_version=5.9
