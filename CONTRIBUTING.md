# Contributing to Delete Save Versions

Thanks for helping! Bug reports, ideas and pull requests are all welcome.

## Reporting a bug or suggesting a feature

Open an [issue](https://github.com/mttfntn/delete-save-versions-blender/issues/new/choose) and pick a form:

- **Bug report:** say which Blender version and Delete Save Versions version you use, your operating system, your Save Versions and Skip Versions settings, and which files were in the folder before and after.
- **Feature request:** describe what you're trying to do, not only the solution you have in mind.

First, check whether someone has already opened an issue for the same thing. Security problems go through [SECURITY.md](SECURITY.md), not public issues.

## Changing the code

[HANDOVER.md](HANDOVER.md) explains how the extension is organised and the pitfalls already found. Read it before a larger change.

1. **Fork** the repository and create a branch for your change.
2. You need **Blender 5.3** (the only supported version) and Python 3.
3. Run the tests from the repo root. They run in a separate, headless Blender with a throwaway profile, so your own add-ons and preferences stay out of it, and they only create and delete files in temporary folders. Create the profile folders first: Blender ignores ones that don't exist.

   ```
   mkdir -p /tmp/dsv/config /tmp/dsv/scripts /tmp/dsv/extensions
   export BLENDER_USER_CONFIG=/tmp/dsv/config BLENDER_USER_SCRIPTS=/tmp/dsv/scripts BLENDER_USER_EXTENSIONS=/tmp/dsv/extensions
   blender --background --factory-startup --python tests/test_blender.py
   ```

   [HANDOVER.md](HANDOVER.md#how-to-run-the-tests) has the details and the expected result. Never run the tests inside the Blender session you work in, and never try the button next to a real project: it deletes files for good.
4. **If you fix a bug,** add a test that fails without your fix.
5. **If you change behaviour on purpose,** compare with the previous version using `tests/snapshot.py` (HANDOVER.md explains how) and explain every difference in the pull request.
6. **Open a pull request.** The template has a short checklist, and CI runs the tests.

### Style

- Keep the names `delete_save_versions`, `draw_top_bar`, `DSV_AddonPreferences`, `DSV_OT_delete_save_versions` and `delete_versions_from`: the tests use them.
- No docstrings on Operator classes; Blender shows them as tooltips. Use `bl_description` and `#` comments.
- Comments must say what the code does; check them when you change the code.
- Keep commits small, with messages that explain what changed and how you checked it.

## License

Delete Save Versions is GPL-3.0-or-later. By contributing, you agree that your contribution is released under the same license.
