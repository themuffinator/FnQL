/*
===========================================================================
Copyright (C) 2026 FnQL contributors

This file is part of FnQL.

FnQL is free software; you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software
Foundation; either version 2 of the License, or (at your option) any later
version.
===========================================================================
*/

#ifndef FNQL_STEAM_AUTH_HPP
#define FNQL_STEAM_AUTH_HPP

#include "fnql_steam_api.h"

namespace fnql::steam {

inline uint64_t ValidateAuthCapabilities(const fnqlSteamProvider_t &provider,
	uint64_t capabilities, uint32_t roles) {
	constexpr uint64_t client = FNQL_STEAM_CAP_CLIENT_AUTH;
	constexpr uint64_t server = FNQL_STEAM_CAP_GAME_SERVER_AUTH;
	constexpr uint64_t legacy = FNQL_STEAM_CAP_AUTH;

	// Older tables may include stubs for the other role. An explicit split
	// always wins, even if a provider also sets the old bit for older hosts.
	if ((capabilities & legacy) && !(capabilities & (client | server))) {
		capabilities |= client | server;
	}
	if (!(roles & FNQL_STEAM_ROLE_CLIENT)
		|| !provider.get_auth_ticket || !provider.cancel_auth_ticket) {
		capabilities &= ~client;
	}
	if (!(roles & FNQL_STEAM_ROLE_GAME_SERVER)
		|| !provider.begin_auth_session || !provider.end_auth_session) {
		capabilities &= ~server;
	}
	if ((capabilities & (client | server)) != (client | server)) {
		capabilities &= ~legacy;
	}
	return capabilities;
}

} // namespace fnql::steam

#endif
