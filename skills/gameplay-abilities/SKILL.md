---
name: gameplay-abilities
description: "Gameplay Ability System (GAS) in UE 5.9 - Ability System Component placement, owner vs avatar, InitAbilityActorInfo timing, replication modes, attribute sets and clamping, Gameplay Effects (instant vs infinite), costs and cooldowns, instancing and net execution policies, prediction limits, Gameplay Cues. Load for \"GAS\", \"Gameplay Ability\", \"Ability System Component\", \"ASC\", \"AttributeSet\", \"Gameplay Effect\", \"GE\", \"Gameplay Cue\", \"cooldown\", \"SetByCaller\", \"meta attribute\", \"InitAbilityActorInfo\", \"local predicted\", \"Lyra abilities\"."
---

# Gameplay Ability System (UE 5.9)

Plugin: Gameplay Abilities. General replication and Iris: gameplay-framework-networking.

## ASC placement
- One ASC per actor. Several ASCs on one actor break attribute registration and the interface lookup.
- Players: PlayerState is usually best. State then survives respawn (new pawn).
- Pawn: only when abilities and effects should reset on respawn.
- Mixed persistence: put the ASC on PlayerState. Removing effects is easier than migrating them.
- PlayerController: the ASC doc allows it in rarer cases. It exists only on the server and owning client.
- Epic's best-practices tutorial calls it invalid for multiplayer for that reason. Prefer PlayerState when other clients need the state.
- AIController exists only on the server. For bots set `bWantsPlayerState = true` and use the PlayerState.
- Implement `IAbilitySystemInterface` in C++. Without it lookup falls back to `FindComponentByClass`.
- The interface cannot be implemented in Blueprint.

## Owner vs avatar
- OwnerActor = persistent representation (PlayerState, controller, the actor itself).
- AvatarActor = physical body in the world. Can be null; abilities must handle that.
- Owner must resolve via `GetOwner` chain to the player's PC, PS or Pawn.
- Call `InitAbilityActorInfo(Owner, Avatar)` on server and client separately. Call again when either changes.
- Client trap: the PlayerController may replicate after the PlayerState and ASC.
- Locally predicted abilities fail until the PC is cached. Call init from `APlayerController::OnRep_PlayerState` (Lyra 5.6 fix).
- "Gameplay Ability Owner" is not network ownership. Remote activation needs a locally controlled owner.

## Replication mode
- Mode (`EGameplayEffectReplicationMode`) controls active GE info only.
- Full: all clients get full active GE info (durations, tag counts).
- Mixed: owner and autonomous proxy get full info; simulated proxies get minimal info. Epic rule of thumb: use Mixed.
- Minimal: even the owner gets minimal GE info. Rarely useful.
- Full only when other players must see remaining durations. Profile the cost.
- Attributes replicate through the attribute set in every mode, if marked replicated.
- Tag counts are internal source counts. Game code checks presence only. Simulated proxies lack counts unless Full.
- ASCs never send full ability state to all clients. The mode sets how much GE info non-owners get.

## Attributes
- Attributes and Attribute Sets are C++ only.
- Base value = before modifiers. Current value = after active GE modifiers.
- Each attribute set on an ASC must be a different class. Split sets by actor needs (health vs weapon stats).
- Preferred: create sets as default subobjects in the constructor. They need no runtime replication.
- Keep a `UPROPERTY` reference to a DSO set. Else GC can remove it (PIE world duplication runs GC).
- The constructor set is the archetype. Bind delegates in `PostInitializeComponents` or `BeginPlay`.
- Server-spawned sets replicate; client-spawned sets are temporary. Add sets well before GEs that use them.
- `ATTRIBUTE_ACCESSORS_BASIC` ships in `AttributeSet.h` since 5.6.
- Init options: `DefaultStartingData` (needs an `AttributeMetaData` DataTable or the set is not created).
- Or curve tables via `InitAttributeSetDefaults`, rows `Group.AttributeSet.Attribute`. Add a `Default` group fallback.
- `AttributeMetaData` Min Value / Max Value columns do nothing by default.

## Clamping
- No built-in clamping. Clamp in `PreAttributeBaseChange` and `PreAttributeChange`.
- This hides unclamped values from every observer.
- `PreAttributeChange` enforces rules only. Do not trigger gameplay reactions there.
- Damage: write a meta attribute (`Damage`) from GEs; convert and clamp in `PostGameplayEffectExecute` (Lyra `ULyraHealthSet`).
- After MaxHealth changes, re-clamp Health yourself.
- SetByCaller supplies runtime magnitudes by tag. It pairs with meta attributes; not an alternative.

## Gameplay Effects
- Duration: Instant, Infinite or Has Duration. Periodic effects are both added and executed.
- Instant changes the Base value. Use for permanent changes (Health).
- Infinite/duration keep the modifier. Use for values recalculated on equip/unequip (MaxHealth, speed).
- GE behavior lives in GE Components (native-only). One component instance per GE, shared by all applications.
- Executions (`UGameplayEffectExecutionCalculation`) cover math that modifiers cannot.
- GE Context does not keep objects alive. Use `TWeakObjectPtr` for context pointers.
- Custom context: override `AllocGameplayEffectContext` in your `UAbilitySystemGlobals` (Lyra pattern).

## Abilities
- Grant abilities on the server only.
- Activate via `TryActivateAbility` (runs `CanActivateAbility` then `CallActivateAbility`).
- Abilities work through Ability Tasks, not Tick. Tasks end at latest when the ability ends.
- Always call `EndAbility`. A never-ended ability keeps blocking tags and other abilities.
- Cost and cooldown are GE classes. `CommitAbility` applies both; `CommitAbilityCost` / `CommitAbilityCooldown` split the timing.
- Check the commit return value. On failure end the ability cleanly.
- Commit predicts only inside a scoped prediction window: `ActivateAbility` callstack or some Ability Task callbacks.
- Cooldown = any active GE granting the cooldown GE's tags. Share tags to share cooldowns.
- Input ID binding is not used in Epic's shipped titles. Large projects follow Lyra's tag-driven input.
- Event-triggered abilities: override `ActivateAbilityFromEvent` to read the payload.

## Instancing and net execution
- Instanced per Actor: one object reused. Clean member state between runs. Good for replication.
- Instanced per Execution: new object each run. Fine for rare abilities only.
- Non-Instanced: deprecated since 5.5, even though the 5.9 page still documents it.
- Replicated properties on abilities: deprecated since 5.5. Timing vs activation RPCs is unpredictable.
- Replication Policy covers instance state and events, not activation/end replication.
- Local Predicted: client runs at once; server can reject and roll back.
- Local Only: runs locally, no replication to the server. Server runs it only when the client is the host or single-player.
- Server Initiated: starts on the server, propagates to clients (delay, no prediction). Server Only: server, never replicates to clients.

## Prediction limits
- GEs apply on clients only with a valid prediction key. Attributes, cues and tags predict with their GE.
- Predicted instant modifiers act as temporary infinite GEs (delta). Catch-up or rejection removes the predicted delta.
- Executions do not predict; only attribute modifiers do. Keep damage (executions) server-authoritative.
- Not predicted: GE removal, periodic ticks (DoTs).
- Predicted attributes need `REPNOTIFY_Always` plus `GAMEPLAYATTRIBUTE_REPNOTIFY` in the OnRep.
- No prediction across frames: timers and latent nodes end the window.
- Chained activations (triggered events) cannot roll back out of the box.
- So apply tags, cues and attribute changes through GEs, not direct calls.
- NPC interaction goes through a locally owned actor plus a replicated ability or server RPC.

## Lifecycle, stacking, cancellation
- Stacking options: threshold build-up, capped stack count, refresh or append duration, independent instances. Define overflow.
- Ability tags: Activation Owned/Required/Blocked Tags, Cancel/Block Abilities With Tag.
- Lyra adds a Tag Relationship mapping on the ASC and Activation Groups (Independent, Exclusive Replaceable, Exclusive Blocking).
- Pawn-granted abilities must be revoked on unpossess or death. ASC on PlayerState keeps them otherwise (Lyra Pawn Extension Component).
- Test: server-rejected activation, cancel mid-task, respawn with a new avatar.

## Gameplay Cues
- Cosmetic only. Cues are unreliable; some clients may miss them.
- Tags must start with `GameplayCue.`.
- Gameplay-relevant sync goes through Ability Tasks (e.g. Play Montage task).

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
