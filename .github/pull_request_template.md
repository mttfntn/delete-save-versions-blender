## What this changes

<!-- What does the pull request do, and why? Link the issue it fixes, e.g. "Fixes #12". -->

## How it was tested

- [ ] `blender --background --factory-startup --python tests/test_blender.py` passes in an isolated Blender 5.3 (existing scratch `BLENDER_USER_*` dirs, see CONTRIBUTING.md)
- [ ] For a bug fix: a new test that fails without the fix
- [ ] Behaviour compared with the previous version using `tests/snapshot.py`, every difference explained
- [ ] Tried by hand in Blender (built zip, scratch profile, a throwaway .blend in a temporary folder) if it changes what users see

## Checklist

- [ ] `delete_save_versions`, `draw_top_bar`, `DSV_AddonPreferences`, `DSV_OT_delete_save_versions` and `delete_versions_from` keep their names (the tests use them)
- [ ] No docstrings on Operator classes (they become tooltips)
- [ ] Comments match the code
- [ ] README updated if users will notice the change
