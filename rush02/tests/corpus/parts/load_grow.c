#include "rush.h"

char	*ft_load(char *path)
{
	char	piece[257];
	char	*text;
	char	*old;
	int		fd;
	int		n;

	fd = open(path, O_RDONLY);
	if (fd < 0)
		return (NULL);
	text = s_cut("", 0);
	n = read(fd, piece, 256);
	while (text && n > 0)
	{
		piece[n] = '\0';
		old = text;
		text = s_join(old, piece);
		free(old);
		n = read(fd, piece, 256);
	}
	close(fd);
	return (text);
}
