// Standalone, no Unreal or Steam dependencies. Compile with C++17 or newer, assertions enabled.
#include "../Plugins/BallSession/Source/BallSession/Private/BallJoinCode.h"
#include <cassert>
#include <iostream>
#include <random>

static void Check(std::uint32_t Id)
{
	const auto Code = BallJoinCode::Encode(Id);
	std::uint32_t Result = ~Id;
	assert(Code.size() == 19);
	assert(BallJoinCode::Decode(Code, Result) && Result == Id);
	for (const char* Separator : {"", "-", ".", "  "})
	{
		std::string Input;
		for (char Ch : Code)
		{
			if (Ch == ' ')
				Input += Separator;
			else
				Input += static_cast<char>(Ch - 'A' + 'a');
		}
		assert(BallJoinCode::Decode(Input, Result) && Result == Id);
	}
	std::string Legacy(7, '2');
	auto Value = Id;
	for (int Index = 6; Index >= 0; --Index)
	{
		Legacy[Index] = "23456789abcdefghjklmnpqrstuvwxyz"[Value % 32];
		Value /= 32;
	}
	assert(BallJoinCode::Decode(Legacy, Result) && Result == Id);
}

int main()
{
	Check(0);
	Check(UINT32_MAX);
	std::mt19937 Random(42);
	for (int Index = 0; Index < 100000; ++Index)
		Check(Random());
	std::uint32_t Id = 0;
	assert(BallJoinCode::Decode("Arch-BALL.band bArk", Id) && Id == 0x00010203);
	assert(BallJoinCode::Decode("4pu-ze 4s", Id) && Id == 2880417880u);
	assert(BallJoinCode::Encode(Id) == "PUMP RAMP REED GOAL");
	std::cout << "4PUZE4S = " << Id << " = " << BallJoinCode::Encode(Id) << '\n';
	for (auto Bad : {"", "222222", "6222222", "2222I22", "22222222", "127.0.0.1", "222.22.2.2",
	                 "localhost", "192.168.1.2:7777", "ARCH BALL BAND", "ARCH BALL BAND XXXX",
	                 "AR-CHBALLBANDBARK", "ARCHBALLBANDBARKX"})
		assert(!BallJoinCode::Decode(Bad, Id));
	std::cout << "All checks passed\n";
}
