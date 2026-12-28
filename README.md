<div align="center">

<img src="assets/banner.svg" alt="IAM Home Alone: a house whose three rooms open with three keys" width="100%"/>

</div>

# TryHackMe: IAM Home Alone

**Advent of Cyber 2026, Day 23** | AWS IAM enumeration and role assumption | Author: exploitcartel

> [!NOTE]
> **About these pictures.** The 30 screenshots are from the live lab. In screenshot 03 the temporary password and both access keys are **blacked out**; nothing else is edited. The drawings in `assets/*.svg` are explanatory diagrams made by [`assets/make_assets.py`](assets/make_assets.py), not captures.

> [!IMPORTANT]
> **The whole escalation uses permissions that were granted on purpose.** A user with almost nothing may assume a role that can read one bucket; the bucket holds an access code and the name of a second role; that role can run one Lambda function; the function returns the flag. Nothing is exploited: the lesson is what a chain of small grants adds up to.

## Dossier at a glance

| Step | Identity | What it does | Result |
|---|---|---|---|
| 1 | temporary IAM user `085543854962` | read IAM | 6 users, the policy, the roles |
| 2 | `PowerPlantAuditRole` | read S3 | access code and next role |
| 3 | `PowerPlantOpsRole` | test a Lambda function | access granted |
| 4 | `PowerPlantUnlock` | checks the code | flag |

**Final flag:** `THM{th3_f1n4l_sh0wd0wn}`

---

## The story

Techo has locked McSkidy and Echo out of the Wareville Power Plant's AWS account. McSkidy still has an old temporary IAM user with no interesting permissions of its own. Echo's advice: enumerate first.

![Floor plan of the chain: temporary user, audit role, ops role, Lambda function, with a dashed direct door from the user to the ops role](assets/fig_floorplan.svg)

*Figure 1. The route at a glance. The solid arrows are the path that was walked; the dashed one is a second permission the policy also grants (explained in the escalation section).*

---

## Task 1: Introduction and environment setup

The AWS lab environment is generated from the room's **Cloud Details** panel.

![Cloud Information panel with no active environment](images/01_cloud_details_no_allocation.png)

*Figure 2. Before generation: no allocation.*

![Cloud Information panel showing the environment as ready](images/02_environment_ready.png)

*Figure 3. The environment is ready and expires after about an hour.*

![Credentials tab with the password and access keys blacked out](images/03_credentials_tab.png)

*Figure 4. The Credentials tab: console link, user name (the 12-digit account number), password and access keys. The three secret values are redacted here.*

![AWS sign-in page](images/04_aws_console_home_signed_in.png)

*Figure 5. The AWS sign-in page reached from the console link, showing a notice about the new sign-in experience.*

![IAM user sign-in form with the account ID filled in](images/05_iam_user_signin_form.png)

*Figure 6. The IAM user sign-in form, with the account ID pre-filled.*

![Console Home after signing in as the temporary user](images/06_console_home_after_login.png)

*Figure 7. Console Home as the temporary user. The AWS Health widget already says there is no permission.*

---

## Task 2: Enumeration

**Theory:** an IAM user is an identity with its own login. Its permissions come from policies attached directly or through groups.

![IAM Dashboard with access denied messages](images/07_iam_dashboard.png)

*Figure 8. The IAM dashboard: `iam:GetAccountSummary` and `iam:ListAccountAliases` are denied. A denial is information too: it names the action and the ARN of the caller.*

![IAM users list with six users](images/08_iam_users_list_6_users.png)

*Figure 9. The IAM users list: six users.*

**Question: How many IAM users are there in total in this account?** `6`

They are the temporary user (`085543854962`), `mcskidy`, `echo`, `techo` and two numeric accounts (`000000000000`, `111111111111`) that look like decoys.

---

## Task 3: Finding a way

**Theory:** a role is an identity with no password of its own. It has to be assumed, and only by whoever is allowed to.

![Roles page listing 25 roles](images/09_roles_search_powerplant.png)

*Figure 10. The Roles page: 25 roles across two pages. The visible first page shows AWS-managed and service-linked roles; the lab's own `PowerPlant*` roles are further down the list.*

![Permissions tab of the temporary user showing TempUserPolicy](images/10_temp_user_permissions_tab.png)

*Figure 11. The user has exactly one policy attached directly, `TempUserPolicy`, and a permissions boundary is set.*

![Policy search for TempUserPolicy](images/11_policies_search_tempuserpolicy.png)

*Figure 12. Finding the policy among 1653: one match, described "This is just temporary."*

![TempUserPolicy summary tab](images/12_tempuserpolicy_summary_tab.png)

*Figure 13. The summary view. It gives services and access levels, which is not enough to see the exact resources.*

![Full JSON of TempUserPolicy](images/13_tempuserpolicy_json_full.png)

*Figure 14. The JSON view, which is where the answer is. Open the image to read it at full size.*

![The ten statements of TempUserPolicy with the two AssumeRole rows highlighted](assets/fig_policy.svg)

*Figure 15. The same JSON as a table. `AssumeRoleA` targets `PowerPlantAuditRole` and `AssumeRoleB` targets `PowerPlantOpsRole`. The policy also lets the user inspect the policies of the audit role only, which is the clearest hint about where to start.*

**Question: What is the name of the first role you found?** `PowerPlantAuditRole`

---

## Task 4: Escalation

**Theory:** *Switch role* is the console form of `sts:AssumeRole`. It temporarily replaces your permissions with the role's, without signing out.

### Becoming the auditor

![Account menu with the Switch role button](images/14_account_menu_dropdown.png)

*Figure 16. The account menu, where *Switch role* lives.*

![Switch Role form for PowerPlantAuditRole](images/15_switch_role_form_auditrole.png)

*Figure 17. The form needs only the account ID and the role name.*

![Access denied to iam:GetPolicy while assuming PowerPlantAuditRole](images/16_switched_to_auditrole_access_denied_iam.png)

*Figure 18. Now running as `PowerPlantAuditRole`: reading `TempUserPolicy` is denied. A switched role does not keep the user's permissions.*

### Into the vault

![Searching for S3](images/17_search_s3.png)

*Figure 19. Looking for S3.*

![One S3 bucket named wareville-powerplant-vault](images/18_s3_buckets_list.png)

*Figure 20. One bucket: `wareville-powerplant-vault-085543854962`.*

![Four objects in the bucket](images/19_bucket_objects_list.png)

*Figure 21. Four objects: `ops-access.txt`, `password.txt`, `powerplant-status.txt` and `techo-notes.txt`.*

![password.txt content](images/20_password_txt_content.png)

*Figure 22. The content of `password.txt`.*

![password.txt object properties](images/21_password_txt_properties.png)

*Figure 23. Its properties: 15 bytes, the same length as the string above.*

**Question: What is the access code you found inside the vault?** `TechoWasHere99`

![ops-access.txt content naming PowerPlantOpsRole](images/22_ops_access_txt_content.png)

*Figure 24. `ops-access.txt` names the second role.*

**Question: What is the name of the second role, the one found in the vault file?** `PowerPlantOpsRole`

### Becoming ops

![Switch Role form for PowerPlantOpsRole](images/23_switch_role_form_opsrole.png)

*Figure 25. Switching to `PowerPlantOpsRole`.*

![Object details denied while assuming PowerPlantOpsRole](images/24_switched_to_opsrole_s3_access_denied.png)

*Figure 26. As the ops role, the same S3 object can no longer be opened: the two roles have different permissions.*

![Matrix of allowed, denied and untested access per identity](assets/fig_matrix.svg)

*Figure 27. What the screenshots show for each identity. Empty cells were not tried.*

> [!TIP]
> **A shortcut hiding in the policy.** `AssumeRoleB` lets the temporary user assume `PowerPlantOpsRole` **directly**; the vault file is not needed to be allowed in. The vault is still needed for the access code. This was read from the policy and not tried in the console.

---

## Task 5: Unlock

**Theory:** AWS Lambda runs code on demand. The console's *Test* feature invokes a function with your own input and shows the output.

![Searching for Lambda](images/25_search_lambda.png)

*Figure 28. Looking for Lambda.*

![Four event functions including PowerPlantUnlock](images/26_lambda_event_functions_list.png)

*Figure 29. Four functions; `PowerPlantUnlock` is the one that matters.*

![Source code of PowerPlantUnlock](images/27_powerplantunlock_code.png)

*Figure 30. The source is readable by the ops role.*

```python
def handler(event, context):
    expected = os.environ['EXPECTED_PASSWORD']
    password = (event or {}).get('password', '')

    if not password or password != expected:
        return {
            "status": "ACCESS DENIED",
            "message": "Invalid or missing access code. PowerPlant systems remain locked.",
            "components": [f"[ ] {c} - LOCKED" for c in COMPONENTS]
        }

    flag = ssm.get_parameter(Name=os.environ['FLAG_PARAM_NAME'])['Parameter']['Value']
    return {
        "status": "ACCESS GRANTED",
        "components": [f"[X] {c} - UNLOCKED" for c in COMPONENTS],
        "flag": flag
    }
```

`COMPONENTS` is the list Reactor Core, Cooling System, Turbine Control, Main Gate, Security Doors, and `ssm` is a `boto3` SSM client.

![Decision flow of the handler](assets/fig_lambda.svg)

*Figure 31. One string comparison decides between a locked plant and the flag, which is fetched from SSM Parameter Store.*

The test event carries the code from the vault:

```json
{
  "password": "TechoWasHere99"
}
```

![Test event JSON](images/28_test_event_json_password_set.png)

*Figure 32. The test event.*

![ACCESS GRANTED output](images/29_access_granted_output.png)

*Figure 33. `ACCESS GRANTED`, components unlocked.*

![The flag at the end of the response](images/30_flag_in_output.png)

*Figure 34. The end of the response, with the flag.*

---

## Answer table

| Task | Question | Answer |
|------|----------|--------|
| 2 | Total IAM users in the account | `6` |
| 3 | Name of the first role found | `PowerPlantAuditRole` |
| 4 | Access code found inside the vault | `TechoWasHere99` |
| 4 | Name of the second role (from the vault file) | `PowerPlantOpsRole` |
| 5 | Final flag | `THM{th3_f1n4l_sh0wd0wn}` |

## Takeaways for defenders

- **Review chains, not single policies.** Each grant looks small; together they lead from a throwaway user to the plant controls.
- **Remove old temporary users.** This one still existed and could assume two roles.
- **Do not keep access codes and role hints in a bucket** that an audit role can read.
- **Alert on `AssumeRole` and Lambda test invocations** by identities that do not normally use them.

---

<div align="center">

**exploitcartel**

</div>
