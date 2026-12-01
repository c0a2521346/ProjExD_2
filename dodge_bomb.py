import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DELTA = {
    pg.K_UP: (0,-5),
    pg.K_DOWN:(0,+5),
    pg.K_LEFT:(-5,0),
    pg.K_RIGHT:(+5,0),
}


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectか爆弾Rect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:  # 横方向判定
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface, tmr: int) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    引数：画面Surface
    戻り値：なし
    """
    bo_img = pg.Surface((WIDTH, HEIGHT))  # 黒い矩形用のSurface
    pg.draw.rect(bo_img, (0, 0, 0), (0, 0, WIDTH, HEIGHT))
    bo_img.set_alpha(200)  # 透明度
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH//2, HEIGHT//2))
    bo_img.blit(txt, txt_rct)
    cry_img = pg.image.load("fig/8.png")  # 泣いているこうかとん
    bo_img.blit(cry_img, cry_img.get_rect(center=(txt_rct.left-60, HEIGHT//2)))
    bo_img.blit(cry_img, cry_img.get_rect(center=(txt_rct.right+60, HEIGHT//2)))
    score = fonto.render(f"Time: {tmr/50:.1f}s", True, (255, 255, 255))  # 追加
    bo_img.blit(score, score.get_rect(center=(WIDTH//2, HEIGHT//2+80)))  # 追加
    screen.blit(bo_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    大きさの異なる爆弾Surfaceのリストと加速度のリストを作る
    引数：なし
    戻り値：爆弾Surfaceのリスト，加速度のリストのタプル
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs 


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量の合計値タプルに対応するこうかとん画像Surfaceの辞書を返す
    引数：なし
    戻り値：{移動量タプル: rotozoomしたSurface}
    """
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_img_r = pg.transform.flip(kk_img, True, False)  # 右向き
    kk_dict = {
        (0, 0): kk_img,
        (-5, 0): kk_img,                                      # 左
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 1.0),    # 左上
        (0, -5): pg.transform.rotozoom(kk_img_r, 90, 1.0),    # 上
        (+5, -5): pg.transform.rotozoom(kk_img_r, 45, 1.0),   # 右上
        (+5, 0): kk_img_r,                                    # 右
        (+5, +5): pg.transform.rotozoom(kk_img_r, -45, 1.0),  # 右下
        (0, +5): pg.transform.rotozoom(kk_img_r, -90, 1.0),   # 下
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 1.0),     # 左下
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect,
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    orgからdstへ向かう方向ベクトルを返す
    引数1 org：爆弾Rect
    引数2 dst：こうかとんRect
    引数3 current_xy：現在の速度ベクトル
    戻り値：ノルムが√50の方向ベクトル（距離が300未満なら current_xy をそのまま返す）
    """
    diff_x = dst.centerx - org.centerx
    diff_y = dst.centery - org.centery
    norm = math.sqrt(diff_x**2 + diff_y**2)
    if norm < 300:  # 近いときは慣性で直進
        return current_xy
    return diff_x/norm*math.sqrt(50), diff_y/norm*math.sqrt(50)   


def draw_time(screen: pg.Surface, tmr: int) -> None:
    """
    生存時間を画面左上に表示する
    引数1 screen：画面Surface
    引数2 tmr：経過フレーム数（50フレームで1秒）
    戻り値：なし
    """
    fonto = pg.font.Font(None, 50)
    txt = fonto.render(f"Time: {tmr/50:.1f}s", True, (0, 0, 0))
    screen.blit(txt, [10, 10])


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 爆弾用の空Surface
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円
    bb_img.set_colorkey((0, 0, 0))  # 黒を透明にする
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 
        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾の衝突判定
            gameover(screen, tmr)
            return
        
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_img = kk_imgs[tuple(sum_mv)]    # 移動方向に応じた画像    
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 画面外なら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前の位置に戻す
        screen.blit(kk_img, kk_rct)
        
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        idx = min(tmr//500, 9)
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        bb_img = bb_imgs[idx]
        bb_rct.width = bb_img.get_rect().width    # Rectの大きさを更新
        bb_rct.height = bb_img.get_rect().height
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横方向にはみ出た
            vx *= -1
        if not tate:  # 縦方向にはみ出た
            vy *= -1
        screen.blit(bb_img, bb_rct)
        draw_time(screen, tmr)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
