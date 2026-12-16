from aiyo_all_countries_shared.intake.domain import Address, Jurisdiction, Parcel


class SyntheticResolver:
    supported = Jurisdiction('TEST-A', True, 'Synthetic screening available')
    unsupported = Jurisdiction('TEST-B', False, 'Outside synthetic pilot coverage')
    addresses = (
        Address('1 Demo Lane', 'synthetic-v1', (Parcel('1/DP100', supported),)),
        Address('2 Demo Lane', 'synthetic-v1', (
            Parcel('2/DP100', supported), Parcel('3/DP100', supported))),
        Address('4 Demo Lane', 'synthetic-v1', (Parcel('4/DP100', unsupported),)),
    )

    def resolve(self, query: str) -> Address | None:
        for address in self.addresses:
            if query.casefold() == address.canonical.casefold():
                return address
            for parcel in address.parcels:
                if query.casefold() == parcel.parcel_id.casefold():
                    return Address(address.canonical, address.source, (parcel,))
        return None
