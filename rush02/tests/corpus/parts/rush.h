#ifndef RUSH_H
# define RUSH_H

# include <fcntl.h>
# include <stdlib.h>
# include <unistd.h>

@STORE_H@
@OUT_H@
int		ft_check(char *s);
char	*ft_load(char *path);
int		d_fill(t_dict *d, char *text);
char	*d_word(t_dict *d, char *key);
void	d_clear(t_dict *d);
int		d_line(char *line);
int		n_say(t_dict *d, t_out *out, char *nb);
int		n_three(t_dict *d, t_out *out, char *three);
int		n_scale(t_dict *d, t_out *out, int zeros);
int		n_key(t_dict *d, t_out *out, char *key);
int		o_word(t_out *out, char *word);
int		o_end(t_out *out, int ok);
int		o_error(char *text);
int		s_len(char *s);
int		s_same(char *a, char *b);
char	*s_cut(char *s, int len);
char	*s_join(char *a, char *b);
int		s_line(char *s);

#endif
