#!/usr/bin/env bash
# Add/remove VPN DNS servers from active network services without
# removing unrelated manual DNS entries. Matching VPN addresses are removed
# on disconnect even if they were already configured manually.
# Optionally scope one private domain to a fixed nameserver (see dns.conf below).
# Usage: dns-helper.sh add|remove dns1,dns2,...
set -euo pipefail

if [[ $# -ne 2 || ( "$1" != "add" && "$1" != "remove" ) || -z "$2" ]]; then
	printf 'Usage: %s add|remove dns1,dns2,...\n' "$0" >&2
	exit 2
fi

action="$1"
IFS=',' read -ra vpn_dns <<< "$2"

contains() {
	local needle="$1"; shift
	for x in "$@"; do [[ "$x" == "$needle" ]] && return 0; done
	return 1
}

# Optional private resolver, configured in dns.conf next to this script (never
# committed): "domain=<name>" and "nameserver=<ipv4>". It persists across VPN
# disconnects so private services resolve on the LAN and through the VPN.
# Do not replace a resolver installed by another tool or by the user.
domain="" nameserver=""
conf="$(dirname "$0")/dns.conf"
if [[ -r "$conf" ]]; then
	while IFS='=' read -r key value || [[ -n "$key" ]]; do
		case "$key" in domain) domain="$value" ;; nameserver) nameserver="$value" ;; esac
	done < "$conf"
fi
octet="(25[0-5]|2[0-4][0-9]|1?[0-9]{1,2})"
# Only "add" needs the config; "remove" must still clean up VPN DNS if it is broken.
if [[ "$action" == "add" && -n "$domain$nameserver" ]] && ! [[ "$domain" =~ ^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$ && "$nameserver" =~ ^$octet(\.$octet){3}$ ]]; then
	printf 'Invalid domain/nameserver in %s\n' "$conf" >&2
	exit 1
fi
if [[ "$action" == "add" && -n "$domain" ]]; then
	resolver_dir=/etc/resolver
	resolver_file="$resolver_dir/$domain"
	resolver_config=$'# Managed by wireguard/dns-helper.sh\nnameserver '"$nameserver"$'\n'
	if [[ -e "$resolver_file" || -L "$resolver_file" ]]; then
		if [[ -L "$resolver_file" || "$(cat "$resolver_file")" != "${resolver_config%$'\n'}" ]]; then
			printf 'Existing resolver conflicts with the configured resolver: %s\n' "$resolver_file" >&2
			exit 1
		fi
	else
		mkdir -p "$resolver_dir"
		printf '%s' "$resolver_config" > "$resolver_file"
		chmod 644 "$resolver_file"
	fi
fi

while IFS= read -r service; do
	# Disabled services still need cleanup if they were active on VPN connect.
    if [[ "$service" == \** ]]; then
        [[ "$action" == "add" ]] && continue
        service="${service#\*}"
    fi

	current="$(networksetup -getdnsservers "$service" 2>/dev/null || true)"
	[[ "$current" == *"aren't any"* ]] && current=""
	current_list=()
	while IFS= read -r ip; do
		[[ -z "$ip" ]] || current_list+=("$ip")
	done <<< "$current"

	new_list=()
	if [[ "$action" == "add" ]]; then
		new_list=("${vpn_dns[@]}")
		for ip in "${current_list[@]:-}"; do
			[[ -z "$ip" ]] && continue
			contains "$ip" "${vpn_dns[@]}" || new_list+=("$ip")
		done
	else
        removed=false
		for ip in "${current_list[@]:-}"; do
			[[ -z "$ip" ]] && continue
			if contains "$ip" "${vpn_dns[@]}"; then
                removed=true
            else
                new_list+=("$ip")
            fi
		done
        "$removed" || continue
	fi

	if [[ ${#new_list[@]} -eq 0 ]]; then
		networksetup -setdnsservers "$service" Empty
	else
		networksetup -setdnsservers "$service" "${new_list[@]}"
	fi
done < <(networksetup -listallnetworkservices | tail -n +2)
