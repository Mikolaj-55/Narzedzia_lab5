from src.models import Apartment, ApartmentSettlement, Bill, Parameters, Tenant, TenantSettlement, Transfer


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True
    
    def get_apartment_costs(self, apartment_key:str, year:int=None, month:int=None) -> float | None:
        total_bills=0.0
        if not ((month is None or (1<=month<=12 and isinstance(month, int))) and (year is None or isinstance(year, int))):
            return None
        for apartment in self.apartments.values():
            if apartment.key==apartment_key:
                for bill in self.bills:
                    if bill.apartment==apartment_key and (year is None or (bill.settlement_year==year and (bill.settlement_month==month or month is None))):
                        total_bills+=bill.amount_pln
                return total_bills
        return None

    def create_apartment_settlement(self, apartment_key:str, year:int, month:int) -> ApartmentSettlement | None:
        total_bills = self.get_apartment_costs(apartment_key, year, month)
        if total_bills is None:
            return None
        total_rents = 0.0
        total_transfers = 0.0
        tenants_in_apartment = []
        for tenant in self.tenants.keys():
            if self.tenants[tenant].apartment == apartment_key:
                tenants_in_apartment.append(tenant)
                from_year, from_month = map(int, self.tenants[tenant].date_agreement_from.split('-')[:2])
                to_year, to_month = map(int, self.tenants[tenant].date_agreement_to.split('-')[:2])
                if (from_year < year or (from_year == year and from_month <= month)) and (to_year > year or (to_year == year and to_month >= month)):
                    total_rents+=self.tenants[tenant].rent_pln
        for transfer in self.transfers:
            if transfer.tenant in tenants_in_apartment and transfer.settlement_year == year and transfer.settlement_month == month:
                total_transfers += transfer.amount_pln
        return ApartmentSettlement(
            apartment=apartment_key,
            month=month,
            year=year,
            total_rent_pln=total_rents,
            total_bills_pln=total_bills,
            total_due_pln=total_transfers-total_bills
        )

    def create_tenants_settlement(self, apartment_settlement:ApartmentSettlement) -> list[TenantSettlement] | None:
        if apartment_settlement is None or self.get_apartment_costs(apartment_settlement.apartment, apartment_settlement.year, apartment_settlement.month) is None:
            return None
        tenants_settlements = []
        tenants_in_apartment = []
        for tenant in self.tenants.keys():
            if self.tenants[tenant].apartment == apartment_settlement.apartment:
                tenants_in_apartment.append(tenant)
        if len(tenants_in_apartment) != 0:
            for tenant in tenants_in_apartment:
                tenants_settlements.append(TenantSettlement(
                    tenant=tenant,
                    apartment_settlement=apartment_settlement.apartment,
                    month=apartment_settlement.month,
                    year=apartment_settlement.year,
                    rent_pln=self.tenants[tenant].rent_pln,
                    bills_pln=0.0,
                    total_due_pln=apartment_settlement.total_due_pln/len(tenants_in_apartment),
                    balance_pln=0.0
                ))
        return tenants_settlements
        