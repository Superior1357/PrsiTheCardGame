def compute_x(x_border_size, screen_width, division):
    def comp_x(i, x_border = x_border_size, scr_width = screen_width, div = division):
        return (i + 1 / 2) * x_border + i * (scr_width - (div + 1) * x_border) // div
    return comp_x

def compute_y(y_border_size, screen_height, division):
    def comp_y(i, y_border = y_border_size, scr_height = screen_height, div = division + 1):
        return y_border + i * 1.5 * screen_height // div
    return comp_y
