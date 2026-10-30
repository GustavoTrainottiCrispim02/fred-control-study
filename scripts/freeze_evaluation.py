"""Create the pre-run scientific snapshot once; do not use to conceal amendments."""
from fred_control.environment import verify_project_environment
from fred_control.evaluation import freeze_evaluation

if __name__ == '__main__':
    record = freeze_evaluation(verify_project_environment())
    print('Frozen before evaluation:', record['frozen_at_utc'], 'files:', len(record['files']))
