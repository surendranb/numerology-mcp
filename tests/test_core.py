from numerology_mcp import core

def test_reduce_preserves_master():
    v, chain, _ = core.reduce_number(29, preserve_master=True)
    assert v == 11
    assert "2+9=11" in chain

def test_pythagorean_life_path():
    # 1995-05-14 -> Year 1+9+9+5=24->6, Month 5, Day 1+4=5 -> 16 -> 7 (karmic 16)
    res = core.pythagorean_profile("1995-05-14", "Ada Lovelace")
    assert res["life_path"]["value"] == 7
    assert 16 in res["life_path"]["karmic"]
    assert "name_numbers" in res

def test_chaldean_name():
    res = core.chaldean_name_calc("Asha")
    # A(1)+S(3)+H(5)+A(1)=10 -> 1
    assert res["compound_total"] == 10
    assert res["single_total"] == 1

def test_vedic_mulank_bhagyank():
    res = core.vedic_numerology("1995-05-14")
    assert res["mulank"]["value"] == 5   # 1+4=5 Mercury
    assert res["bhagyank"]["value"] == 7 # 1+9+9+5+0+5+1+4=34->7 Ketu

def test_lo_shu_grid():
    res = core.lo_shu_grid("1995-05-14", gender="male")
    assert res["driver_mulank"] == 5
    assert res["conductor_bhagyank"] == 7
    assert len(res["grid"]) == 3
