import yaml
import json
import sys
import argparse


def parse_sim_name(sim_name):
    """
    Parse simulation_name into components.
    Each underscore-delimited field may contain multiple dot-delimited keys.
    """
    parts = sim_name.split('_')
    if len(parts) != 8:
        raise ValueError(
            f"ERROR: sim_name must contain exactly 8 fields separated by '_'. "
            f"Found {len(parts)} fields."
        )

    sim_config = {
        "modelname": parts[0].split('-'),
        "task": parts[1].split('-'),
        "domain": parts[2].split('-'),
        "resolution": parts[3].split('-'),
        "processes": parts[4].split('-'),
        "forcing": parts[5].split('-'),
        "other": parts[6].split('-'),
        "compset": parts[7].split('-')
    }

    return sim_config


def validate_field(field_name, values, acceptable):
    """
    Validate a list of keys against acceptable values.
    """
    for v in values:
        if v not in acceptable:
            raise ValueError(
                f"ERROR: Invalid key '{v}' in field '{field_name}'. "
                f"Allowed values: {sorted(acceptable)}"
            )


def validate_sim_config(sim_config, acceptable_keys):
    """
    Validate parsed simulation_name fields against acceptable keys JSON.
    """

    # task: list of valid strings
    if "task" in acceptable_keys:
        validate_field(
            "task",
            sim_config["task"],
            acceptable_keys["task"]
        )

    # domain: dictionary keys
    if "domain" in acceptable_keys:
        validate_field(
            "domain",
            sim_config["domain"],
            acceptable_keys["domain"].keys()
        )

    # resolution: list of valid strings
    if "resolution" in acceptable_keys:
        validate_field(
            "resolution",
            sim_config["resolution"],
            acceptable_keys["resolution"]
        )

    print("All validated simulation_name fields are valid.")


def main():
    parser = argparse.ArgumentParser(
        description="Validate simulation YAML against acceptable simulation_name keys."
    )
    parser.add_argument(
        "--yaml", required=True,
        help="Path to simulation YAML file"
    )
    parser.add_argument(
        "--keys", required=True,
        help="Path to acceptable_keys.json"
    )

    args = parser.parse_args()

    # Load YAML
    try:
        with open(args.yaml, "r") as f:
            config_data = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"ERROR: YAML file not found: {args.yaml}")
        sys.exit(1)

    sim_name = config_data.get("simulation_name")
    if not sim_name:
        print("ERROR: 'simulation_name' not found in YAML file.")
        sys.exit(1)

    # Parse simulation_name
    try:
        sim_config = parse_sim_name(sim_name)
    except ValueError as e:
        print(e)
        sys.exit(1)

    # Load acceptable keys
    try:
        with open(args.keys, "r") as f:
            acceptable_keys = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: acceptable keys JSON not found: {args.keys}")
        sys.exit(1)

    # Validate
    try:
        validate_sim_config(sim_config, acceptable_keys)
    except ValueError as e:
        print(e)
        sys.exit(1)

    # Optional summary
    print("\nParsed simulation_name:")
    for k, v in sim_config.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

