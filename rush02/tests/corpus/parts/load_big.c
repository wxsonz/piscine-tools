#include "rush.h"

char	*ft_load(char *path)
{
	char	*text;
	int		fd;
	int		n;

	fd = open(path, O_RDONLY);
	if (fd < 0)
		return (NULL);
	text = malloc(20001);
	n = -1;
	if (text)
		n = read(fd, text, 20000);
	close(fd);
	if (n < 0)
	{
		free(text);
		return (NULL);
	}
	text[n] = '\0';
	return (text);
}
