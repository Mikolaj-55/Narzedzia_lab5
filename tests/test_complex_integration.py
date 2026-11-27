from src.manager import Manager
from src.models import Parameters
from src.models import Bill
from src.models import ApartmentSettlement



def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1.5)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 13)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 0)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024.5, 1)
    assert costs is None


def test_apartment_settlement():
    manager = Manager(Parameters())

    settlement = manager.create_apartment_settlement('apart-1', 2024, 1)
    assert settlement is None

    settlement = manager.create_apartment_settlement('apart-polanka', 2024, 1)
    assert settlement.apartment == 'apart-polanka'
    assert settlement.month == 1
    assert settlement.year == 2024
    assert settlement.total_rent_pln == 4200.0
    assert settlement.total_bills_pln == 0.0
    assert settlement.total_due_pln == 0.0

    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    assert settlement.apartment == 'apart-polanka'
    assert settlement.month == 1
    assert settlement.year == 2025
    assert settlement.total_rent_pln == 0.0
    assert settlement.total_bills_pln == 910.0
    assert settlement.total_due_pln == 6590.0


def test_tenants_settlement():
    manager = Manager(Parameters())
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlement(apartment_settlement)
    assert len(tenants_settlements) == 3
    for tenant_settlement in tenants_settlements:
        assert tenant_settlement.tenant in ['tenant-1', 'tenant-2', 'tenant-3']
        assert tenant_settlement.apartment_settlement == apartment_settlement.apartment
        assert tenant_settlement.month == apartment_settlement.month
        assert tenant_settlement.year == apartment_settlement.year
        assert tenant_settlement.total_due_pln == apartment_settlement.total_due_pln / 3

    del manager.tenants['tenant-1']
    del manager.tenants['tenant-2']
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlement(apartment_settlement)
    assert len(tenants_settlements) == 1
    tenants_settlement = tenants_settlements[0]
    assert tenants_settlement.apartment_settlement == apartment_settlement.apartment
    assert tenants_settlement.month == apartment_settlement.month
    assert tenants_settlement.year == apartment_settlement.year
    assert tenants_settlement.total_due_pln == apartment_settlement.total_due_pln

    del manager.tenants['tenant-3']
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlement(apartment_settlement)
    assert len(tenants_settlements) == 0
