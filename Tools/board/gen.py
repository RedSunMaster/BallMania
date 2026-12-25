"""Expands the board's Blueprint graph sources (Tools/board/src/*.bp, with short tokens such as @GS and $GSB) into
Tools/board/*.bp, which board_setup.write_graphs() writes into the Blueprints. Edit src, then:

    python Tools/board/gen.py
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE
T = {"@ROW": "/Game/BallMania/Board/UI/WBP_JarRow", "@DIE": "/Game/BallMania/Board/Core/BP_BoardDie", "@SPACE": "/Game/BallMania/Board/Core/BP_BoardSpace", "@PS": "/Game/BallMania/Board/Core/BP_Board_PS",
     "@GS": "/Game/BallMania/Board/Core/BP_Board_GS", "@GM": "/Game/BallMania/Board/Core/BP_Board_GM",
     "@MGS": "/Game/BallMania/Minigames/Core/BP_Minigame_GS", "@MPS": "/Game/BallMania/Minigames/Core/BP_Minigame_PS",
     "@CHAR": "/Game/BallMania/Core/Characters/BP_Character", "@HUDC": "/Game/BallMania/Board/UI/WBP_BoardHUD.WBP_BoardHUD_C",
     "@DIEC": "/Game/BallMania/Board/Core/BP_BoardDie.BP_BoardDie_C", "@SPACEC": "/Game/BallMania/Board/Core/BP_BoardSpace.BP_BoardSpace_C",
     "@PL": "/Game/BallMania/UI/WBP_PromptLine", "@GI": "/Game/BallMania/Minigames/Core/BP_BallMania_GI",
     "@DEF": "/Game/BallMania/Minigames/Core/BP_MinigameDefinition",
     "@JARC": "/Game/BallMania/Board/Core/BP_BoardJar.BP_BoardJar_C", "@CARTC": "/Game/BallMania/Board/Core/BP_BoardCart.BP_BoardCart_C",
     "@ARROWS": "/Game/BallMania/Board/Core/BP_BoardForkArrows", "@ARROWSC": "/Game/BallMania/Board/Core/BP_BoardForkArrows.BP_BoardForkArrows_C",
     "@ROUTE": "/Game/BallMania/Board/Core/BP_BoardRoute", "@ROUTEC": "/Game/BallMania/Board/Core/BP_BoardRoute.BP_BoardRoute_C",
     "@LIFE": "/Game/BallMania/Board/Core/BP_BoardLife", "@LIFEC": "/Game/BallMania/Board/Core/BP_BoardLife.BP_BoardLife_C",
     "@JAR": "/Game/BallMania/Board/Core/BP_BoardJar", "@WEAR": "/Game/BallMania/Customise/BP_BallWear",
     "@BPC": "/Game/BallMania/Board/Core/BP_Board_PC",
     "@SHARDS": "/Game/BallMania/Board/Core/BP_BoardShardBurst", "@SHARDSC": "/Game/BallMania/Board/Core/BP_BoardShardBurst.BP_BoardShardBurst_C"}
GSB = "(bind _gs (cast `@GS` (`GameplayStatics.GetGameState`)))"
GIB = "(bind _gi (cast `/Game/BallMania/Minigames/Core/BP_BallMania_GI` (`GameplayStatics.GetGameInstance`)))"

def put(name, text):
    # Explicit component pins avoid actor/component searches every cosmetic tick.
    text = text.replace("$SPRAY", "\n".join(
        f"  (`self.Scatter` (`self.Crumb{i}`) Age {i}.0)" for i in range(14)))
    for k in sorted(T, key=len, reverse=True):
        text = text.replace(k, T[k])
    text = text.replace("$GSB", GSB.replace("@GS", T["@GS"])).replace("$GIB", GIB)
    open(os.path.join(OUT, name + ".bp"), "w", encoding="utf-8").write(text.strip() + "\n")

for f in sorted(os.listdir(os.path.join(HERE, "src"))):
    put(f[:-3], open(os.path.join(HERE, "src", f), encoding="utf-8").read())
print(sorted(f for f in os.listdir(OUT) if f.endswith(".bp")))
