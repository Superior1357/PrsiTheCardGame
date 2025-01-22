def compute_x(i, x_border_size, screen_width):
    return (i + 5 / 8) * x_border_size + i * (screen_width - 9 * x_border_size) // 8

def compute_x_frame(i, frame_width, frame_border_size = 0, button_division = 5):
    return i * (frame_width - (button_division + 1) * frame_border_size) // button_division

def compute_y_down(y_border_size, screen_height):
    return - y_border_size + 3 * screen_height // 4

def compute_y_center(y_border_size, screen_height):
    return - y_border_size + 1.5 * screen_height // 4

def compute_y_top(y_border_size, **kwargs):
    return - y_border_size