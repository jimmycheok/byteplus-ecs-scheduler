  # ECS Scheduler — BytePlus Instance Auto Start/Stop

  Automated scheduler to start and stop BytePlus ECS instances on a daily schedule using cron jobs, reducing compute costs during off-hours.

  ## Overview

  - **Location**: `~/ecs-scheduler/` on the scheduler instance
  - **How it works**: Two Python scripts (`start_instances.py`, `stop_instances.py`) call the BytePlus/Volcengine API to start/stop instances listed in `instances.txt`, triggered by cron
  - **Default schedule**: Stop at 10 PM MYT, Start at 8 AM MYT

  > **Important**: The instance running this scheduler must NOT be listed in `instances.txt`, otherwise it cannot start the others back up.

  ## Directory Structure

  ~/ecs-scheduler/
  ├── venv/                  # Python virtual environment
  ├── .env                   # API credentials (AK/SK/Region)
  ├── instances.txt          # List of instance IDs to manage
  ├── start_instances.py     # Script to start all listed instances
  ├── stop_instances.py      # Script to stop all listed instances
  └── scheduler.log          # Cron job output log

  ## Managing Instances

  Edit the instance list:

  ```bash
  nano ~/ecs-scheduler/instances.txt

  Add an instance — append the instance ID on a new line:

  i-xxxxxxxxxxxx1
  i-xxxxxxxxxxxx2
  i-xxxxxxxxxxxx6    <-- newly added

  Remove an instance — delete the line or comment it out with #:

  i-xxxxxxxxxxxx1
  i-xxxxxxxxxxxx2
  # i-xxxxxxxxxxxx3   <-- temporarily excluded

  No restart or reload is needed. Changes take effect on the next scheduled run.

  Instance IDs can be found in BytePlus Console > ECS > Instances (starts with i-).

  Changing the Schedule

  Edit cron:

  crontab -e

  Cron format:

  MIN HOUR * * * command

  ┌───────┬────────────┐
  │ Field │   Value    │
  ├───────┼────────────┤
  │ MIN   │ 0–59       │
  ├───────┼────────────┤
  │ HOUR  │ 0–23 (UTC) │
  └───────┴────────────┘

  Time Conversion (MYT = UTC+8)

  ┌──────────┬───────────────┐
  │ MYT Time │   UTC Hour    │
  ├──────────┼───────────────┤
  │ 6:00 AM  │ 22 (prev day) │
  ├──────────┼───────────────┤
  │ 7:00 AM  │ 23 (prev day) │
  ├──────────┼───────────────┤
  │ 8:00 AM  │ 0             │
  ├──────────┼───────────────┤
  │ 9:00 AM  │ 1             │
  ├──────────┼───────────────┤
  │ 12:00 PM │ 4             │
  ├──────────┼───────────────┤
  │ 6:00 PM  │ 10            │
  ├──────────┼───────────────┤
  │ 8:00 PM  │ 12            │
  ├──────────┼───────────────┤
  │ 10:00 PM │ 14            │
  ├──────────┼───────────────┤
  │ 12:00 AM │ 16            │
  └──────────┴───────────────┘

  Examples

  Stop at 10 PM MYT, start at 8 AM MYT (current default):

  0 14 * * * /root/ecs-scheduler/venv/bin/python /root/ecs-scheduler/stop_instances.py >> /root/ecs-scheduler/scheduler.log 2>&1
  0 0 * * * /root/ecs-scheduler/venv/bin/python /root/ecs-scheduler/start_instances.py >> /root/ecs-scheduler/scheduler.log 2>&1

  Weekdays only (Mon–Fri):

  0 14 * * 1-5 /root/ecs-scheduler/venv/bin/python /root/ecs-scheduler/stop_instances.py >> /root/ecs-scheduler/scheduler.log 2>&1
  0 0 * * 1-5 /root/ecs-scheduler/venv/bin/python /root/ecs-scheduler/start_instances.py >> /root/ecs-scheduler/scheduler.log 2>&1

  Stop all weekend (stop Friday 10 PM, start Monday 8 AM):

  0 14 * * 5 /root/ecs-scheduler/venv/bin/python /root/ecs-scheduler/stop_instances.py >> /root/ecs-scheduler/scheduler.log 2>&1
  0 0 * * 1 /root/ecs-scheduler/venv/bin/python /root/ecs-scheduler/start_instances.py >> /root/ecs-scheduler/scheduler.log 2>&1

  ▎ Replace /root/ with your home path if not running as root. Check with echo $HOME.

  After editing, verify with:

  crontab -l

  Manual Start/Stop

  Activate the virtual environment and run directly:

  cd ~/ecs-scheduler
  source venv/bin/activate

  # Stop all instances
  python stop_instances.py

  # Start all instances
  python start_instances.py

  Checking Logs

  # View recent log entries
  tail -20 ~/ecs-scheduler/scheduler.log

  # Follow log in real time (wait for next cron run)
  tail -f ~/ecs-scheduler/scheduler.log

  Successful output looks like:

  [OK] Stopped i-xxxxxxxxxxxx1
  [OK] Stopped i-xxxxxxxxxxxx2

  Failed output:

  [FAIL] i-xxxxxxxxxxxx3: <error message>

  Updating API Credentials

  nano ~/ecs-scheduler/.env

  BYTEPLUS_AK=your_new_access_key
  BYTEPLUS_SK=your_new_secret_key
  BYTEPLUS_REGION=ap-southeast-1

  Credentials are from BytePlus Console > IAM > Access Keys.

  Troubleshooting

  ┌───────────────────────────┬────────────────────────────────────────────────────────────────────────────┐
  │          Problem          │                                  Solution                                  │
  ├───────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
  │ Cron not running          │ Check systemctl status cron                                                │
  ├───────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
  │ Scripts fail silently     │ Check ~/ecs-scheduler/scheduler.log                                        │
  ├───────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
  │ ModuleNotFoundError       │ Ensure cron uses the venv python path: /root/ecs-scheduler/venv/bin/python │
  ├───────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
  │ bad minute cron error     │ Ensure no extra spaces/tabs, use single spaces between fields              │
  ├───────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
  │ Instances not starting    │ Verify instance IDs in instances.txt match the BytePlus console            │
  ├───────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
  │ Permission denied on .env │ Run chmod 600 ~/ecs-scheduler/.env                                         │
  └───────────────────────────┴────────────────────────────────────────────────────────────────────────────┘

  Cost Notes

  - Stopped instances still incur charges for cloud disks and elastic IPs — only compute cost is saved
  - The scheduler instance must remain running 24/7 — use the smallest instance type available
