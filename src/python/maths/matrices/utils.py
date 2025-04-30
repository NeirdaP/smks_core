def mult_mtx_pos(mtx, pos):
    # mtx [0:15]
    # pos [0:2]
    return [
        mtx[0] * pos[0] + mtx[4] * pos[1] + mtx[8] * pos[2] + mtx[12],
        mtx[1] * pos[0] + mtx[5] * pos[1] + mtx[9] * pos[2] + mtx[13],
        mtx[2] * pos[0] + mtx[6] * pos[1] + mtx[10] * pos[2] + mtx[14]
    ]
