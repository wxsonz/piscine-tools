#include "rush.h"

char	*ft_load(char *path)
{
	char	*text;
	char	c;
	int		fd;
	int		i;

	fd = open(path, O_RDONLY);
	if (fd < 0)
		return (NULL);
	text = malloc(100000);
	i = 0;
	while (text && i < 99999 && read(fd, &c, 1) > 0)
		text[i++] = c;
	close(fd);
	if (text)
		text[i] = '\0';
	return (text);
}
