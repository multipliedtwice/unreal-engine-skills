---
name: gameplay-abilities
description: "Gameplay Ability System (GAS) in UE 5.9 - Ability System Component placement, owner vs avatar, InitAbilityActorInfo timing, replication modes, attribute sets and clamping, Gameplay Effects, costs and cooldowns, instancing policies, prediction limits, Gameplay Cues. Load for \"GAS\", \"Gameplay Ability\", \"Ability System Component\", \"ASC\", \"AttributeSet\", \"Gameplay Effect\", \"GE\", \"Gameplay Cue\", \"cooldown\", \"SetByCaller\", \"meta attribute\", \"InitAbilityActorInfo\", \"local predicted\", \"Lyra abilities\"."
---

# Gameplay Ability System (UE 5.9)

Plugin: Gameplay Abilities. General replication and Iris: gameplay-framework-networking.

## ASC placement
- One ASC per actor. Several ASCs on one actor break attribute registration and the interface lookup.
- Mixed persistence: put the ASC on PlayerState. Removing effects is easier than migrating them.
- Implement `IAbilitySystemInterface` in C++. Without it lookup falls back to `FindComponentByClass`.

## Owner vs avatar
- Call `InitAbilityActorInfo(Owner, Avatar)` on server and client separately. Call again when either changes.
- Client trap: the PlayerController may replicate after the PlayerState and ASC.
- Locally predicted abilities fail until the PC is cached. Call init from `APlayerController::OnRep_PlayerState` (Lyra 5.6 fix).
- "Gameplay Ability Owner" is not network ownership. Remote activation needs a locally controlled owner.

## Replication mode
- Mode (`EGameplayEffectReplicationMode`) controls active GE info only.
- Minimal: even the owner gets minimal GE info. Rarely useful.
- Full only when other players must see remaining durations. Profile the cost.
- Tag counts are internal source counts. Game code checks presence only. Simulated proxies lack counts unless Full.
- Loose tag replication (`EGameplayTagReplicationState`): `None`, `SimulatedTagOnly`, `TagOnly`, `CountToOwner`, `TagAndCountToAll`.
- Tag net indices: `FastReplication` needs identical tag lists on client and server. `bDynamicReplication` builds indices per connection instead.

## Attributes
- Sets created in the constructor are the archetype. Bind delegates in `PostInitializeComponents` or `BeginPlay`.
- Server-spawned sets replicate; client-spawned sets are temporary. Add sets well before GEs that use them.
- `ATTRIBUTE_ACCESSORS_BASIC` ships in `AttributeSet.h` since 5.6.
- Init options: `DefaultStartingData` (needs an `AttributeMetaData` DataTable or the set is not created).
- Or curve tables via `InitAttributeSetDefaults`, rows `Group.AttributeSet.Attribute`. Add a `Default` group fallback.
- `AttributeMetaData` Min Value / Max Value columns do nothing by default.

## Clamping
- No built-in clamping. Clamp in `PreAttributeBaseChange` and `PreAttributeChange`.
- SetByCaller supplies runtime magnitudes by tag. It pairs with meta attributes; not an alternative.

## Gameplay Effects
- Duration: Instant, Infinite or Has Duration. Periodic effects are both added and executed.
- GE behavior lives in GE Components (native-only). One component instance per GE, shared by all applications.
- GE Context does not keep objects alive. Use `TWeakObjectPtr` for context pointers.
- 5.8: `FActiveGameplayEffectHandle(int32)` deprecated; the global handle map is gone. Use `GenerateNewHandle(ASC)` or `GetInstantExecutedHandle()`.

## Abilities
- Activate via `TryActivateAbility` (runs `CanActivateAbility` then `CallActivateAbility`).
- Cost and cooldown are GE classes. `CommitAbility` applies both; `CommitAbilityCost` / `CommitAbilityCooldown` split the timing.
- Commit predicts only inside a scoped prediction window: `ActivateAbility` callstack or some Ability Task callbacks.
- Default ability tags: `SetAssetTags` (was `AbilityTags`), constructor only. NonInstanced abilities deprecated since 5.5.

## Instancing and replication policy
- Instanced per Execution: new object each run. Fine for rare abilities only.
- Non-Instanced: deprecated since 5.5, even though the 5.9 page still documents it.
- Replicated properties on abilities: deprecated since 5.5. Timing vs activation RPCs is unpredictable.
- Replication Policy covers instance state and events, not activation/end replication.

## Prediction limits
- GEs apply on clients only with a valid prediction key. Attributes, cues and tags predict with their GE.
- Predicted instant modifiers act as temporary infinite GEs (delta). Catch-up or rejection removes the predicted delta.
- Predicted attributes need `REPNOTIFY_Always` plus `GAMEPLAYATTRIBUTE_REPNOTIFY` in the OnRep.
- No prediction across frames: timers and latent nodes end the window.
- Chained activations (triggered events) cannot roll back out of the box.
- NPC interaction goes through a locally owned actor plus a replicated ability or server RPC.

## Lifecycle, stacking, cancellation
- Stack overflow fires `OverflowEffects`. `bDenyOverflowApplication` rejects an application made at the stack limit (no duration/context refresh); below the limit with `bClearStackOnOverflow` off, the remaining stacks still apply. `bClearStackOnOverflow` clears only together with deny.
- Accepted stacks follow `StackDurationRefreshPolicy`: `RefreshOnSuccessfulApplication`, `NeverRefresh`, `ExtendDuration` (adds the new spec's duration).
- Ability tags: Activation Owned/Required/Blocked Tags, Cancel/Block Abilities With Tag.
- Pawn-granted abilities must be revoked on unpossess or death. ASC on PlayerState keeps them otherwise (Lyra Pawn Extension Component).
- Test: server-rejected activation, cancel mid-task, respawn with a new avatar.

## Gameplay Cues
- Cues are cosmetic only. Gameplay-relevant sync goes through Ability Tasks (e.g. Play Montage task).

## Debug
- Gameplay Debugger and Visual Logger show ability activation state.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-the-unreal-engine-gameplay-ability-system
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-abilities-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-effects-for-the-gameplay-ability-system-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-attributes-and-attribute-sets-for-the-gameplay-ability-system-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/abilities-in-lyra-in-unreal-engine
- https://dev.epicgames.com/community/learning/tutorials/DPpd/unreal-engine-gameplay-ability-system-best-practices-for-setup
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/EGameplayEffectReplicationMode
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/FPredictionKey
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/UGameplayAbility
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-component-and-gameplay-attributes-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/UGameplayAbility/SetAssetTags
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-5-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/EGameplayTagReplicationState?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/GameplayTags/UGameplayTagsSettings?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/FActiveGameplayEffectHandle?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/UGameplayEffect?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/EGameplayEffectStackingDurationP-?application_version=5.9
