---
name: audio-systems
description: "Audio in UE 5.9 - MetaSounds, sound concurrency and voice limits, attenuation and occlusion cost, stream caching and audio memory, platform audio and compression overrides, submixes, Audio Modulation, Audio Gameplay Volumes, Audio Insights, Windows WASAPI backend. Load for \"audio\", \"sound\", \"MetaSound\", \"Sound Cue\", \"sound concurrency\", \"voice limit\", \"max channels\", \"attenuation\", \"audio occlusion\", \"stream caching\", \"audio memory\", \"submix\", \"reverb\", \"Audio Modulation\", \"control bus\", \"Audio Gameplay Volume\", \"Audio Insights\", \"WASAPI\"."
---

# Audio Systems (UE 5.9)

## MetaSounds
- Each MetaSound is its own audio rendering engine: a DSP graph per source.
- Triggers are sample-accurate (1/48000 s at 48 kHz).
- MetaSounds render async to the Audio Mixer, on the same tasks as source decoding.
- Presets reference a graph and override its inputs. Use presets for variants, not graph copies.
- Drive inputs from gameplay through the Audio Component parameter interface (BP or C++).
- 5.8: MetaSound Templates: C++ UStructs that rebuild a graph from exposed properties.

## Concurrency (voice control)
- Max Count = active sounds in a group before the Resolution Rule acts.
- All active components count, not only audible ones.
- Source Buses take two Max Count slots: source plus bus.
- Rules: Prevent New, Stop Oldest, Stop Quietest, Stop Farthest Then Oldest, Stop Farthest Then Prevent New, Stop Lowest Priority Then Prevent New.
- Volume Scale ducks older sounds; applied after Stop Quietest to avoid thrashing.
- Retrigger time rejects sounds that start too soon. Those ignore virtualization settings.
- Platform Max Channels: effective value = smaller of platform and global setting.
- Priority Attenuation (in attenuation settings) lowers priority by distance or curve when channels run out.
- Virtualization Mode (Sound Base), for sounds stopped by concurrency, priority or channel cap:
- Disabled. Play When Silent keeps a voice; a looping sound stopped by limits restarts on realization.
- Restart: loop restarts from the start. Seek Restart (Experimental): no voice, seeks into the loop.
- Any Play When Silent wave in a Sound Cue forces the whole cue to Play When Silent.
- Engineering tests: protect dialogue/UI with priority; stress voice stealing in combat plus streaming; watch Audio Insights virtualized sounds.

## Attenuation and occlusion
- Non-Spatialized Radius blends to 2D near the listener. Stops panning jumps on big sources.
- Binaural spatialization uses the platform's Spatialization Plugin (Project Settings > Platforms > Audio).
- Occlusion traces between source and listener on Occlusion Trace Channel (default Visibility).
- Exclude objects by setting their response to that channel to Ignore. Consider a custom Audio trace channel.
- Simple collision for occlusion is much cheaper. Complex collision fixes false occlusion on odd shapes.
- Low Occlusion Interpolation Time reacts fast but can sound extreme.
- Reverb send by constant value suits non-spatialized ambience, not point sources.

## Audio memory and stream caching
- Stream Caching moves compressed audio out of USoundWave to the end of the .pak.
- Enable per platform: Cook Overrides > Use Stream Caching (labelled Experimental in the doc).
- Max Cache Size (KB) is a hard limit for compressed audio, except headers and retained/kept sounds.
- Value 0 falls back to 32 KB. Chunk size: Max Size Per Streaming Chunk (KB).
- Sizing example from Epic: 32 MB at 256 KB chunks = 128 chunks; 32 playing sounds leave 96 for priming.
- Multi-chunk playing sounds keep their next chunk resident. 32 long streams take up to 32 more: 64 left. Size for concurrent long streams.
- Many short sounds waste the cache with tiny chunks.
- `au.streamcaching.MinimumCacheUsage` (0-1) raises the chunk count. Set before the streaming manager starts.
- `au.streamcaching.TrimCacheWhenOverBudget` default 1. Keep it on when MinimumCacheUsage > 0 (prevents a leak).
- `au.streamcaching.ReadRequestPriority` orders audio reads against texture and geometry streaming.
- Loading Behavior per Sound Wave or Sound Class: Prime on Load, Retain on Load (first chunk stays forever).
- Retain only what must start instantly. Too many retained waves starve the cache.
- `Prime Sound For Playback` before an expected play. Sound Cues can be primed but fire no delegate.

## Platform audio settings
- Per platform: Audio Mixer Sample Rate, Callback Buffer Size, Number of Buffers to Enqueue.
- Smaller callback buffer = lower latency, more CPU. More buffers = more latency, safer on busy job pools.
- Number of Source Workers splits sources evenly across workers.
- Override Compression Times + Duration Threshold: shorter sounds fully decompress on load.
- Maximum Branches on Random SoundCue nodes preloads only that many branches. Big memory saver.
- Sound Cue Cook Quality strips all other quality levels at cook.
- Compression Quality Modifier scales all quality settings per platform (0.5 halves them).
- 5.8: Windows default backend switched from XAudio2 to WASAPI (`AudioMixerWasapi`). XAudio2 is opt-in fallback.

## Submixes and effects
- Submix graph ends at the master submix endpoint.
- Auto Disable turns silent submixes off after Auto Disable Time. Use it to save CPU.
- Submix Effect Presets sit in Submix Effect Chains. Add/clear effects at runtime from BP.
- Envelope follower and spectral analysis delegates exist per submix for gameplay-reactive audio.

## Modulation and volumes
- Audio Modulation plugin is disabled by default. Enable it for control buses and bus mixes.
- It drives float parameters (volume, pitch) from components and Blueprint.
- Audio Gameplay Volumes: modular components on volumes or any actor; react when the listener enters/exits.
- AGV effects apply to sounds inside or outside the volume, per listener position. Proxies work without volume actors.

## Debugging
- Audio Insights: live parameters, mute/solo, virtualized sound tracking.
- Traces standalone Windows builds and networked console builds via Unreal Insights.
- Custom Audio Insights plugins: template under `Engine/Plugins/AudioInsights/Templates/`.

## Checklist
1. Concurrency group on every gameplay-spammed sound (footsteps, impacts, weapons).
2. Max Channels set per platform; priority attenuation on ambient beds.
3. Occlusion on simple collision; custom trace channel if Visibility misfires.
4. Stream cache sized from peak concurrent sounds; retained waves audited.
5. Random Sound Cue branch limit set on memory-tight platforms.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-the-next-generation-sound-sources-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sound-concurrency-reference-guide
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sound-attenuation-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/an-overview-of-audio-stream-caching-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/platform-audio-settings-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-submixes-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-modulation-overview-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-gameplay-volumes-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/VirtualizationMode
