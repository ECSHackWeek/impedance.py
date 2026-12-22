import pytest

from impedance.models.circuits.elements import circuit_elements


@pytest.fixture(autouse=True)
def restore_circuit_elements():
    # tests add to this shared dict; restore in place, others hold a reference
    saved = dict(circuit_elements)
    yield
    circuit_elements.clear()
    circuit_elements.update(saved)
