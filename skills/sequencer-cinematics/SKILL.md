---
name: sequencer-cinematics
description: "Sequencer and cinematics scripting in UE 5.9 - Level Sequence Python API (binding proxies, binding IDs, spawnable/possessable conversion), time units (display rate vs tick resolution vs seconds), 5.9 time-warp play rate, easing, marked frame ranges, camera cut blending, visibility track, completion mode override, C++ shared playback state, Movie Render Queue/Graph job scripting, camera shakes and camera animations, Gameplay Cameras directors. Load for \"Sequencer\", \"Level Sequence\", \"cinematic\", \"MovieScene\", \"sequencer python\", \"binding proxy\", \"spawnable\", \"possessable\", \"camera cut\", \"marked frame\", \"play rate\", \"time warp\", \"ease in\", \"keep state\", \"FSharedPlaybackState\", \"Movie Render Queue\", \"MRQ\", \"Movie Render Graph\", \"camera shake\", \"camera animation\", \"Gameplay Cameras\"."
---

# Sequencer and cinematics scripting (UE 5.9)

Compositing and Take Recorder are not covered. MetaHuman performance export: metahuman-characters.

## Bindings (Python)
- Add tracks on the `MovieSceneBindingProxy`: `MovieSceneBindingExtensions.add_track(binding, track_type)`.
- `MovieSceneSequenceExtensions.get_binding_id(sequence, proxy)` returns a `MovieSceneObjectBindingID`. Valid only inside that same sequence.
- Across shots or sub-sequences use `get_portable_binding_id(root_sequence, destination_sequence, binding)`. Destination = the sequence that resolves the ID, e.g. the one holding the camera cut track.
- `LevelSequenceEditorSubsystem.convert_to_possessable` / `convert_to_custom_binding` return a new proxy. `convert_to_spawnable` returns an array of proxies, one per bound object. Use the returned proxies.
- Save a spawnable's current state: `LevelSequenceEditorSubsystem.save_default_spawnable_state(proxy)`.
- `LevelSequenceActor.set_binding` / `add_binding` with `allow_bindings_from_asset=False`: asset bindings are replaced, the original object is no longer animated, spawnables do not spawn.

## Time units (mixing them is the common bug)
- `set_playback_range` / `_start` / `_end`: display-rate frames.
- `set_view_range` / `set_work_range`: seconds.
- `MovieSceneSection.set_ease_in_duration` / `set_ease_out_duration` (and getters): tick-resolution frames, not display frames. Setting them enables manual ease override.
- `MovieSceneEasingSettings` exposes no Python properties: use the section setters.
- Channel `add_key` takes `time_unit` (default `MovieSceneTimeUnit.DISPLAY_RATE`); pass `TICK_RESOLUTION` for tick frames.

## Play rate (5.9 time warp)
- `MovieSceneSkeletalAnimationParams.play_rate` is a `MovieSceneTimeWarpVariant`, not a float. Use `set_fixed_play_rate(x)`; `to_fixed_play_rate()` raises if the warp is not constant.
- Section-level: `MovieSceneTimeWarpExtensions.set_section_play_rate(section, rate)` replaces any custom time warp. Rate 0 holds the first frame.
- `get_section_play_rate(section)` returns 0 for a fixed-time warp and raises for other warp kinds.

## Marked frames (5.9 ranges)
- 5.9 `MovieSceneMarkedFrame` is a single frame or a half-open [start, end) range. `frame_number` is read-only and deprecated: use `get_start_frame` / `get_end_frame`.
- Add: `add_marked_frame_range_to_sequence(seq, start, end, time_unit, label)` returns the index; start == end gives a single mark.
- Edit: `set_marked_frame_range(seq, idx, start, end, time_unit)`. `set_marked_frame_in_sequence` and `set_marked_frame` are deprecated.
- `set_marked_frame_range` does not re-sort: call `sort_marked_frames` after.
- Comment/color by index: `set_marked_frame_comment`, `set_marked_frame_color`. Comment and label are separate fields.

## Camera cuts and visibility
- Camera cut blending needs Can Blend on the track: `MovieSceneTrackExtensions.set_camera_cut_can_blend(track, True)`. Turning it off removes overlaps and easing.
- Actor visibility track drives `AActor::bHidden` ("Actor Hidden In Game"): hidden in game, still visible in editor. `bHiddenInGame` is the component flag, not this one.

## End state and C++ playback state
- Force end state regardless of section settings: `UMovieSceneSequencePlayer::SetCompletionModeOverride(EMovieSceneCompletionModeOverride::ForceKeepState)` (or `ForceRestoreState`, which works only if set before the sequence starts playing).
- `IMovieScenePlayer::FindSharedPlaybackState()` returns null when none exists. `GetSharedPlaybackState()` asserts if none.
- Code with no player: `MovieSceneHelpers::CreateTransientSharedPlaybackState(WorldContext, Sequence)` (`MovieSceneCommonHelpers.h`).
- `OnFinished` fires only on a natural end, never on `Stop`. Stops fire `OnStop`.
- Event track endpoints fire in the editor (no PIE/SIE) only with Call In Editor set.

## Movie Render Queue / Graph scripting
- `MoviePipelineExecutorJob.set_graph_preset` switches the job to graph config; `set_configuration` switches it back to a preset. Check `is_using_graph_configuration()`.
- Python: `game_mode_override` deprecated, use `soft_game_mode_override`. C++/BP: `GetEffectiveOutputResolution` deprecated, use `GetOverscannedResolution`.
- Render layer `add_modifier` / `get_modifiers` / `remove_modifier` deprecated: use `add_layer_modifier` / `get_layer_modifiers` / `remove_layer_modifier`.

## Cameras (shakes, camera animations, Gameplay Cameras)
- `ULegacyCameraShake` lives in the EngineCameras plugin: `#include "Shakes/LegacyCameraShake.h"`.
- `UDefaultCameraShakeBase` comes with a Perlin noise root pattern. Plain `UCameraShakeBase` needs `RootShakePattern` set.
- Camera animation sequences: `UEngineCamerasSubsystem::PlayCameraAnimation(PC, Sequence, FCameraAnimationParams)` returns an `FCameraAnimationHandle`.
- Default `AActor::CalcCamera` returns the view of the actor's first CameraComponent when `bFindCameraComponentWhenViewTarget` is true; otherwise `GetActorEyesViewPoint()` (Pawns: eye height and view rotation, not actor transform).
- Gameplay Cameras directors (5.9 API): Blueprint, Single, StateTree and `UPriorityQueueCameraDirector`.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneBindingExtensions?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneSequenceExtensions?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneSequenceExtensions?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneObjectBindingID?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelSequenceEditorSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelSequenceActor?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneSection?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneEasingSettings?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneScriptingFloatChannel?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneSkeletalAnimationParams?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneTimeWarpVariant?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneTimeWarpExtensions?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneMarkedFrame?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneMarkedFrame?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneTrackExtensions?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-camera-cut-track-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneCompletionModeOverride?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/AActor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MovieScene/UMovieSceneSequencePlayer
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MovieScene/UMovieSceneSequencePlayer/SetCompletionModeOverride
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MovieScene/FMovieSceneMarkedFrame
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MovieScene/IMovieScenePlayer
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MovieScene/MovieSceneHelpers
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneSequencePlayer?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-event-track-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MoviePipelineExecutorJob?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MoviePipelineGameOverrideSetting?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/MovieRenderPipelineCore/UMoviePipelineBlueprintLibrary
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieGraphRenderLayer?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/EngineCameras/ULegacyCameraShake?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/DefaultCameraShakeBase?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/camera-shakes-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/EngineCameras/UEngineCamerasSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayCameras/UCameraDirector?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayCameras/UPriorityQueueCameraDirector?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cameras-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/APawn/GetActorEyesViewPoint
