import argparse
import asyncio

from enterprise_agent.workflow import build_workflow_async, run_query


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--user-id", default="U001")
    parser.add_argument("--role", default="customer")
    parser.add_argument("--membership", default="VIP")
    parser.add_argument("--thread-id", default="cli-session")
    args = parser.parse_args()
    try:
        workflow = asyncio.run(build_workflow_async())
    except (ImportError, RuntimeError, OSError, ValueError):
        workflow = None
    result = run_query(
        args.query,
        args.user_id,
        args.role,
        args.membership,
        args.thread_id,
        workflow=workflow,
    )
    print(result["final_answer"])


if __name__ == "__main__":
    main()
