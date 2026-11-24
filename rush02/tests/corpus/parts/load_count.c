#include "rush.h"

static int	ft_size(char *path)
{
	char	buf[128];
	int		fd;
	int		n;
	int		size;

	fd = open(path, O_RDONLY);
	if (fd < 0)
		return (-1);
	size = 0;
	n = read(fd, buf, 128);
	while (n > 0)
	{
		size += n;
		n = read(fd, buf, 128);
	}
	close(fd);
	if (n < 0)
		return (-1);
	return (size);
}

char	*ft_load(char *path)
{
	char	*text;
	int		fd;
	int		size;

	size = ft_size(path);
	if (size < 0)
		return (NULL);
	text = malloc(size + 1);
	if (text == NULL)
		return (NULL);
	fd = open(path, O_RDONLY);
	text[size] = '\0';
	if (read(fd, text, size) != size)
		text[0] = '\0';
	close(fd);
	return (text);
}
