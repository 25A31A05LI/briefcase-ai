
---

## 📄 3. `evaluation_phase4/02_DEPLOYMENT_VERIFICATION.md` — Fresh State Proof

```markdown
# Deployment Verification — Fresh State Test

**Run at 9:00 AM, after repo freeze.**  
**Goal:** Prove the system works in a CLEAN environment, as a judge will see it.

---

## 🎯 Why Fresh Incognito?

Judges don't see your browser with 20 tabs and stale localStorage. They see a program that has to work from scratch. This test simulates that.

---

## 🧪 The 5-Minute Fresh Test

### Step 1: Kill everything (30 sec)

```powershell
# Kill the running uvicorn (Ctrl+C in the terminal)
# Close ALL Chrome/Firefox windows
# Close VS Code