from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from models import ProductListing
from run_listing import main


root = Path(__file__).resolve().parent
data_dir = root / "data"

live_file = root / "outputs" / "live_listing.json"
original_content = live_file.read_bytes()

expected_listing = ProductListing.model_validate_json(
    original_content
)


def create_mock_client(response):
    client = MagicMock()

    client.__enter__.return_value = client
    client.chat.completions.create.return_value = response

    return client


def mock_response(content):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content),
                finish_reason="stop"
            )
        ]
    )


with TemporaryDirectory() as directory:
    temporary_dir = Path(directory)

    # Test 1: Invalid input blocked before client creation
    output = temporary_dir / "invalid_input.json"

    with patch("run_listing.create_client") as factory:
        status = main(
            data_dir / "invalid_product.json",
            output_file=output
        )

        assert status == 1
        factory.assert_not_called()
        assert not output.exists()

    print("PASS: Invalid input blocked before client creation")


    # Test 2: Validated output saved correctly
    output = temporary_dir / "nested" / "valid_output.json"

    client = create_mock_client(
        mock_response(original_content.decode("utf-8"))
    )

    with patch("run_listing.create_client", return_value=client) as factory:
        status = main(
            data_dir / "valid_product.json",
            output_file=output
        )

        assert status == 0
        factory.assert_called_once()
        client.chat.completions.create.assert_called_once()
        assert output.is_file()

        saved_listing = ProductListing.model_validate_json(
            output.read_text(encoding="utf-8")
        )

        assert saved_listing == expected_listing

    print("PASS: Validated output saved and revalidated")


    # Test 3: Invalid output not saved
    output = temporary_dir / "invalid_output.json"

    client = create_mock_client(mock_response("{}"))

    with patch("run_listing.create_client", return_value=client):
        status = main(
            data_dir / "valid_product.json",
            output_file=output
        )

        assert status == 1
        assert not output.exists()

    print("PASS: Invalid API output not saved")


    # Test 4: Unexpected API response handled
    output = temporary_dir / "malformed_response.json"

    client = create_mock_client(
        SimpleNamespace(choices=[])
    )

    with patch("run_listing.create_client", return_value=client):
        status = main(
            data_dir / "valid_product.json",
            output_file=output
        )

        assert status == 1
        assert not output.exists()

    print("PASS: Malformed API response handled")


# Test 5: Protect original live evidence
assert live_file.read_bytes() == original_content

print("PASS: Original live API evidence preserved")

print("\nAll runner-level tests passed.")