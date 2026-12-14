#include <iostream>

#include "../code/platform/fnql_steam_auth.hpp"

namespace {

constexpr uint64_t client = FNQL_STEAM_CAP_CLIENT_AUTH;
constexpr uint64_t server = FNQL_STEAM_CAP_GAME_SERVER_AUTH;
constexpr uint64_t legacy = FNQL_STEAM_CAP_AUTH;
constexpr uint32_t bothRoles = FNQL_STEAM_ROLE_CLIENT | FNQL_STEAM_ROLE_GAME_SERVER;
constexpr uint64_t unrelated = FNQL_STEAM_CAP_IDENTITY | (1ull << 40);

// Only the presence of the callbacks matters. No Steam runtime or ticket.
fnqlSteamResult_t FNQL_STEAM_CALL GetTicket(void *, uint32_t, uint32_t *, uint32_t *) {
	return FNQL_STEAM_RESULT_UNSUPPORTED;
}
void FNQL_STEAM_CALL CancelTicket(uint32_t) {}
fnqlSteamResult_t FNQL_STEAM_CALL BeginSession(const void *, uint32_t, uint64_t) {
	return FNQL_STEAM_RESULT_UNSUPPORTED;
}
void FNQL_STEAM_CALL EndSession(uint64_t) {}

} // namespace

int main() {
	fnqlSteamProvider_t provider{};
	int failures = 0;
	auto check = [&](uint64_t reported, uint32_t roles, uint64_t expected, int line) {
		const auto actual = fnql::steam::ValidateAuthCapabilities(provider,
			reported | unrelated, roles);
		if (actual != (expected | unrelated)) {
			std::cerr << "line " << line << " expected " << (expected | unrelated)
				<< " got " << actual << '\n';
			++failures;
		}
	};
#define CHECK(mask, roles, expected) check(mask, roles, expected, __LINE__)

	CHECK(client | server, bothRoles, 0);
	provider.get_auth_ticket = GetTicket;
	CHECK(client, bothRoles, 0);
	provider.cancel_auth_ticket = CancelTicket;
	CHECK(client, bothRoles, client);
	CHECK(legacy, bothRoles, client);
	CHECK(legacy | server, bothRoles, 0);
	provider.begin_auth_session = BeginSession;
	CHECK(client | server, bothRoles, client);
	provider.end_auth_session = EndSession;

	// With both pairs present, only the advertised roles are usable.
	CHECK(0, bothRoles, 0);
	CHECK(client, bothRoles, client);
	CHECK(server, bothRoles, server);
	CHECK(client | server, bothRoles, client | server);
	CHECK(legacy | client, bothRoles, client);
	CHECK(legacy | server, bothRoles, server);
	CHECK(legacy, bothRoles, legacy | client | server);

	// A listen client can gain and lose GameServer ownership at runtime.
	CHECK(legacy, FNQL_STEAM_ROLE_CLIENT, client);
	CHECK(legacy, FNQL_STEAM_ROLE_GAME_SERVER, server);
	CHECK(client | server, FNQL_STEAM_ROLE_CLIENT, client);
	CHECK(client | server, bothRoles, client | server);
	CHECK(client | server, FNQL_STEAM_ROLE_GAME_SERVER, server);
	CHECK(client | server, 0, 0);

	provider.get_auth_ticket = nullptr;
	CHECK(client | server, bothRoles, server);
	provider.cancel_auth_ticket = nullptr;
	CHECK(server, FNQL_STEAM_ROLE_GAME_SERVER, server);
	CHECK(legacy, bothRoles, server);
	CHECK(legacy | client, bothRoles, 0);
	provider.begin_auth_session = nullptr;
	CHECK(server, bothRoles, 0);
	return failures ? 1 : 0;
}
