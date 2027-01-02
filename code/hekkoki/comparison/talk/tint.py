"""肌の顔色を変える(#279)。顔の材質は act.py、首・耳・手の材質は kimono/draw.py で使い、同じ色の変化にそろえる。

pale は彩度を落として赤を弱める(青ざめ)。flush は顔と首の全体を赤くする(力んだとき)。どちらも空の物 Yome の独自の値で動かす。
"""


def driven(socket, root, name):
    d = socket.driver_add("default_value").driver
    d.type = "AVERAGE"
    v = d.variables.new()
    v.targets[0].id, v.targets[0].data_path = root, f'["{name}"]'


def tinted(t, was, root):
    """材質 t の色 was に顔色を掛けた出力を返す。体の点の属性 upper が0の所(鎖骨から下)は、赤くしない"""

    def node(kind, **more):
        n = t.nodes.new(kind)
        for k, x in more.items():
            setattr(n, k, x)
        return n

    less, some = node("ShaderNodeMath", operation="MULTIPLY_ADD"), node("ShaderNodeMath", operation="MULTIPLY")
    less.inputs[1].default_value, less.inputs[2].default_value = -0.20, 1.0  # 彩度 = 1 - 0.20 × pale
    driven(less.inputs[0], root, "pale")
    grey = node("ShaderNodeHueSaturation")
    cold, hot = node("ShaderNodeMixRGB", blend_type="MULTIPLY"), node("ShaderNodeMixRGB", blend_type="MULTIPLY")
    cold.inputs["Color2"].default_value, hot.inputs["Color2"].default_value = (0.86, 0.96, 0.95, 1), (1.0, 0.70, 0.66, 1)
    driven(cold.inputs["Fac"], root, "pale")
    upper = node("ShaderNodeAttribute", attribute_name="upper")
    driven(some.inputs[1], root, "flush")
    for a, b in ((less.outputs[0], grey.inputs["Saturation"]), (upper.outputs["Fac"], some.inputs[0]), (some.outputs[0], hot.inputs["Fac"]), (was, grey.inputs["Color"]), (grey.outputs[0], cold.inputs["Color1"]), (cold.outputs[0], hot.inputs["Color1"])):
        t.links.new(a, b)
    return hot.outputs[0]
