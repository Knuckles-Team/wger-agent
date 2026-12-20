---
name: wger-user-profile
skill_type: skill
description: >-
  Read and update the wger user profile, statistics and trophies, and read the instance reference data (languages, licenses, repetition and weight units, deletion log) via the wger-agent MCP server. Use when the agent must resolve a language or unit id, read the user's profile or statistics before programming training, or audit what was deleted.
license: MIT
tags: [wger, fitness, profile, reference, mcp]
metadata:
  author: Repository Maintainers
  version: '0.1.0'
---
# wger User Profile and Reference Data

Scope: Read and update the wger user profile, statistics and trophies, and read the instance reference data (languages, licenses, repetition and weight units, deletion log) via the wger-agent MCP server. Use when the agent must resolve a language or unit id, read the user's profile or statistics before programming training, or audit what was deleted. Do NOT use for exercises (wger-exercise-library), routines and logs (wger-workout-routines) or nutrition and body progress (wger-nutrition-tracking); prefer those.

Profile, statistics and instance reference data that the other wger skills depend on.

## When to use
- Read the profile (`wger_get_user_profile`) before programming for age, height or unit preferences.
- Update the profile (`wger_update_user_profile`) when the user states new values.
- Resolve a language id, unit id or license id used by other records.
- Plan account provisioning: read the account model with `wger_user_describe_account_model` (the three capability flags are false, provisioning is `first_sign_in`, and `own_profile_readable` is true only when the caller's own token reads its profile). The admin account actions (`wger_user_find_user`, `wger_user_ensure_user`, `wger_user_set_user_state`) answer the typed refusal `NOT_SUPPORTED_UPSTREAM` with the closed alternative `first_sign_in` for create and `identity_group` for disable, because the upstream serves the token owner's profile only.

## When NOT to use
- Exercise search, routines, sessions, nutrition or body measurements; use the skill for that area.

## Steps

1. Read the profile with `wger_get_user_profile`. Verify the response holds the profile fields the request needs.
2. Resolve ids with `wger_get_languages`, `wger_get_repetition_units` or `wger_get_weight_unit_settings`. Verify each numeric id maps to exactly one named entry.
3. Read progress with `wger_get_user_statistics` or `wger_get_user_trophies`. Verify the counts are present before reporting them.
4. Update only stated values with `wger_update_user_profile`. Verify with `wger_get_user_profile` that only the passed fields changed.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| 401 or 403 on profile read | `WGER_ACCESS_TOKEN` missing or wrong | Set `WGER_ACCESS_TOKEN` to a valid API token and call `wger_get_user_profile` again |
| Unit or language id not found | Id guessed instead of resolved | Call `wger_get_languages` or `wger_get_weight_unit_settings` and use the id it lists |
| Profile field unchanged after update | Field name not part of the profile | Compare the keys from `wger_get_user_profile` and pass those exact names |

## Tools
One typed tool per API operation.

| Tool | Purpose |
|------|---------|
| `wger_get_user_profile` | Get the current user's profile. |
| `wger_update_user_profile` | Update user profile. Only the fields that are set are changed. |
| `wger_get_user_statistics` | Get user statistics (workout count, etc.). |
| `wger_get_trophies` | List available trophies. |
| `wger_get_user_trophies` | List user's earned trophies. |
| `wger_get_languages` | List available languages. |
| `wger_get_licenses` | List content licenses. |
| `wger_get_deletion_log` | List deletion log entries. |
| `wger_get_repetition_units` | List repetition unit settings. |
| `wger_get_weight_unit_settings` | List weight unit settings. |
| `wger_user_find_user` | Admin account lookup. Answers `NOT_SUPPORTED_UPSTREAM` before any request; alternative `first_sign_in`. |
| `wger_user_ensure_user` | Admin account create. Answers `NOT_SUPPORTED_UPSTREAM` before any request; alternative `first_sign_in`. |
| `wger_user_set_user_state` | Admin account state change. Answers `NOT_SUPPORTED_UPSTREAM` before any request; alternative `identity_group`. |
| `wger_user_describe_account_model` | The closed account-model record: lookup, create and disable are false, provisioning is `first_sign_in`, own_profile_readable reports whether the caller's own token reads its profile. |

## Gotchas
- `language` and unit fields on other records are numeric ids; resolve them here, not by guessing.
- `wger_update_user_profile` changes only the fields passed.
- Profile data is personal; report only the fields the request needs.
- The instance serves the token owner's profile only: accounts appear at the person's first sign-in and access is granted by group. Plan around the `NOT_SUPPORTED_UPSTREAM` refusals instead of concluding the tool is missing.
- The admin write actions `wger_user_ensure_user` and `wger_user_set_user_state` carry an explicit destructive declaration: the SDK asks the owner to approve them first, and `confirm=true` is only the second approval layer. An approved call still answers `NOT_SUPPORTED_UPSTREAM`.

## Related
- `wger-workout-routines` and `wger-nutrition-tracking` use the unit ids resolved here.
