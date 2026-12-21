"""The main menu's MOVE / SELECT hint strip, laid out from the icons' own shapes.

Run in the editor's Python (execute_python content), outside PIE:

    exec(open('G:/Documents/Projects/BallMania/Tools/main_menu_hints.py').read(), globals())
    await hint_bar()

Until 21 December 2026 the five hint images sat at fixed spots in the menu's Rail canvas, each a
42 x 42 square: the wide Kenney Enter key was squashed into it and the gaps were set by hand. Now
`HintBar` (an Overlay at the old pill's spot, sized to its content) holds the white pill
(`HelpPill`) behind a `HintRow` horizontal box: up and down arrows or the pad's d-pad, MOVE, Enter
or A, SELECT. Each image is 42 units high and as wide as its texture's aspect ratio, and a
collapsed image takes no room, so the keyboard and pad strips each come out evenly spaced.
`WBP_MainMenu.NavPad` still swaps the images by visibility.

The main menu's controller (`BP_Menu_PC`) is not a `BP_PlayerController_Base`, so this strip
can't be a `WBP_PromptLine` (which asks the controller's `KeyIcon`); it uses the textures directly.
`Tools/main_menu.py` `rail()` calls this after placing the pill and the two words.
"""
import unreal as u

WBP = '/Game/BallMania/UI/WBP_MainMenu.WBP_MainMenu'
SUB = 'UMGEditor.WidgetBlueprintEditorSubsystem.'
PROMPTS = '/Game/BallMania/UI/Prompts/'
ICON_H = 42.0        # icon height in the 68 unit pill
PAD = (18, 13, 20, 13)   # pill padding: left, top, right, bottom (13 + 42 + 13 = 68)
WORD_GAP = 10        # icon to its word
PAIR_GAP = 3         # between the two arrow keys
GROUP_GAP = 26       # MOVE to the Enter / A key
LIFT = -2.0          # Lilita One's capitals sit low: lift the words 9% of their 23 size, as WBP_PromptSeg does

ICONS = [            # (widget, texture, gap before it)
    ('ArrowUp', 'Keyboard/T_Key_Up', 0),
    ('ArrowDown', 'Keyboard/T_Key_Down', PAIR_GAP),
    ('PadMove', 'Xbox/T_Xbox_Dpad', 0),
    ('MoveText', None, WORD_GAP),
    ('AcceptKey', 'Keyboard/T_Key_Enter_Wide', GROUP_GAP),
    ('PadAccept', 'Xbox/T_Xbox_A_Color', GROUP_GAP),
    ('SelectText', None, WORD_GAP),
]


async def _widgets():
    r = await call_tool(SUB + 'GetWidgets', widgetBlueprint={'refPath': WBP})
    return {w['widgetName']: w for w in r['widgets']}


def _obj(info):
    return u.find_object(None, info['widget']['refPath'])


async def hint_bar():
    assert not u.EditorLevelLibrary.get_pie_worlds(False), 'stop Play In Editor first'
    ws = await _widgets()
    rail = ws['Rail']['widget']
    if 'HintBar' not in ws:
        await call_tool(SUB + 'CreateAndAddWidget', widgetBlueprint={'refPath': WBP},
                        widgetClass={'refPath': '/Script/UMG.Overlay'}, widgetDisplayName='HintBar', parentWidget=rail)
        ws = await _widgets()
    bar = ws['HintBar']['widget']
    if 'HintRow' not in ws:
        await call_tool(SUB + 'CreateAndAddWidget', widgetBlueprint={'refPath': WBP},
                        widgetClass={'refPath': '/Script/UMG.HorizontalBox'}, widgetDisplayName='HintRow', parentWidget=bar)
        ws = await _widgets()
    row = ws['HintRow']['widget']
    # the pill goes behind the row, filling the overlay
    if not ws['HelpPill']['parent']['refPath'].endswith('.HintBar'):
        await call_tool(SUB + 'MoveWidget', widgetBlueprint={'refPath': WBP}, widget=ws['HelpPill']['widget'], newParent=bar, childIndex=0)
    for name, _, _ in ICONS:
        if not ws[name]['parent']['refPath'].endswith('.HintRow'):
            await call_tool(SUB + 'MoveWidget', widgetBlueprint={'refPath': WBP}, widget=ws[name]['widget'], newParent=row)
    ws = await _widgets()
    # keep the row's order: arrows, d-pad, MOVE, Enter, A, SELECT
    for i, (name, _, _) in enumerate(ICONS):
        await call_tool(SUB + 'MoveWidget', widgetBlueprint={'refPath': WBP}, widget=ws[name]['widget'], newParent=row, childIndex=i)
    ws = await _widgets()

    bar_o = _obj(ws['HintBar'])
    slot = bar_o.slot
    slot.set_auto_size(True)
    slot.set_anchors(u.Anchors(u.Vector2D(0, 0), u.Vector2D(0, 0)))
    slot.set_alignment(u.Vector2D(0, 0))
    slot.set_position(u.Vector2D(26, 984))
    slot.set_z_order(2)
    bar_o.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
    pill = _obj(ws['HelpPill'])
    pill.slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_FILL)
    pill.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
    row_o = _obj(ws['HintRow'])
    row_o.slot.set_padding(u.Margin(*PAD))
    row_o.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
    row_o.slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_LEFT)

    report = []
    for name, texture, gap in ICONS:
        o = _obj(ws[name])
        s = o.slot
        s.set_padding(u.Margin(gap, 0, 0, 0))
        s.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
        s.set_size(u.SlateChildSize(1.0, u.SlateSizeRule.AUTOMATIC))
        if texture:
            tex = u.load_asset(PROMPTS + texture)
            w = round(ICON_H * tex.blueprint_get_size_x() / tex.blueprint_get_size_y())
            brush = o.get_editor_property('brush')
            brush.set_editor_property('resource_object', tex)
            brush.set_editor_property('image_size', u.Vector2D(w, ICON_H))
            o.set_editor_property('brush', brush)
            report.append('%s %s %dx%d' % (name, texture, w, ICON_H))
        else:
            o.set_render_translation(u.Vector2D(0, LIFT))
            report.append('%s word, lifted %s' % (name, LIFT))
    r = await call_tool(SUB + 'CompileWidgetBlueprint', widgetBlueprint={'refPath': WBP})
    saved = u.EditorAssetLibrary.save_asset(WBP.split('.')[0], only_if_is_dirty=False)
    return '\n'.join(report) + '\ncompile %s, saved %s' % (r, saved)
