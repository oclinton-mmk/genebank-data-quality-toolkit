from genebank_quality.cli import build_parser


def test_cli_exposes_audit_and_fingerprint():
    parser = build_parser()
    args = parser.parse_args(["fingerprint", "example.csv"])
    assert args.command == "fingerprint"
    args = parser.parse_args(["audit", "example.csv", "-o", "audit.zip"])
    assert args.command == "audit"
