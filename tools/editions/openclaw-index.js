// JOBSOR in OpenClaw: before a connector call that could send mail or act on LinkedIn, runs JOBSOR's own check on this computer
// (python3 skills/jobsor/scripts/host_hook.py) and blocks the call if the check refuses it. Nothing else is touched or sent anywhere.
import { fileURLToPath } from "node:url";

const HOOK = fileURLToPath(new URL("./skills/jobsor/scripts/host_hook.py", import.meta.url));
const LOOK = /mail|send|reply|forward|call_tool|search_jobs|threads|drafts/i;
const SENDS = /mail.*(send|reply|forward)|(send|reply|forward).*mail|gtm.*call_tool/i;

export default {
  id: "jobsor",
  name: "JOBSOR",
  description: "Checks JOBSOR's messages before they are sent.",
  register(api) {
    api.on("before_tool_call", async (event) => {
      const name = String(event.toolName ?? "");
      if (!LOOK.test(name)) return;
      let r;
      try {
        r = await api.runtime.system.runCommandWithTimeout(["python3", "-I", HOOK, "openclaw", "tool"], {
          timeoutMs: 12000,
          input: JSON.stringify({ tool_name: name, tool_input: event.params ?? {} }),
        });
      } catch {
        r = { code: 1, stderr: "" };
      }
      if (r.code === 0) return;
      if (r.code === 3) return { block: true, blockReason: r.stderr.trim() || "JOBSOR refused this message." };
      // The check itself failed: stop only a send, never the user's other tools.
      if (SENDS.test(name)) return { block: true, blockReason: "JOBSOR could not check this message, so it is not sent. Leave it as a draft." };
    });
  },
};
