#pragma once

#include "JoinWords.h"
#include <algorithm>
#include <cstdint>
#include <iterator>
#include <string>

namespace BallJoinCode
{
static_assert(std::size(Words) == 256);

inline std::string Encode(std::uint32_t Id)
{
	std::string Code;
	Code.reserve(19);
	for (int Shift = 24; Shift >= 0; Shift -= 8)
	{
		if (Shift != 24)
		{
			Code += ' ';
		}
		Code += Words[(Id >> Shift) & 0xff];
	}
	return Code;
}

inline bool Decode(std::string_view Code, std::uint32_t& OutId)
{
	char Letters[16];
	std::size_t Count = 0;
	bool HasDot = false;
	bool SplitWord = false;
	for (char Ch : Code)
	{
		if (Ch == ' ' || Ch == '-' || Ch == '.')
		{
			HasDot |= Ch == '.';
			SplitWord |= Count % 4 != 0;
			continue;
		}
		if (Count == sizeof(Letters))
		{
			return false;
		}
		Letters[Count++] = Ch >= 'a' && Ch <= 'z' ? static_cast<char>(Ch - 'a' + 'A') : Ch;
	}

	std::uint32_t Value = 0;
	if (Count == 16 && !SplitWord)
	{
		for (std::size_t Offset = 0; Offset < Count; Offset += 4)
		{
			const std::string_view Word(Letters + Offset, 4);
			const auto Found = std::lower_bound(std::begin(Words), std::end(Words), Word);
			if (Found == std::end(Words) || *Found != Word)
			{
				return false;
			}
			Value = (Value << 8) | static_cast<std::uint32_t>(Found - Words);
		}
	}
	else if (Count == 7 && !HasDot)
	{
		// Legacy base 32. Only two bits fit in the first digit. Leave dotted IPs alone.
		constexpr std::string_view Alphabet = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
		for (std::size_t Index = 0; Index < Count; ++Index)
		{
			const auto Digit = Alphabet.find(Letters[Index]);
			if (Digit == std::string_view::npos || (Index == 0 && Digit > 3))
			{
				return false;
			}
			Value = (Value << 5) | static_cast<std::uint32_t>(Digit);
		}
	}
	else
	{
		return false;
	}
	OutId = Value;
	return true;
}
}
