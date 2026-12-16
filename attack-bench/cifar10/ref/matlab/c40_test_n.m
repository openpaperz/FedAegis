x = 10:10:200;

%my = [194.7228, 133.1058, 116.3166, 105.39, 99.6861, 97.1701, 96.7734, 95.0278, 93.0908, 94.6937, 93.8565, 92.286, 92.5971, 92.1643, 91.5108, 91.7057, 90.7299, 91.2423, 90.8144, 90.375];
my = [180.50,128.15,111.34,103.92,99.01,97.05,94.70,93.75,92.71,90.51,89.79,90.01,89.25,88.59,88.93,88.02,87.73,87.48,87.98,87.62];
krum = [210.6421, 145.9867, 122.0456, 111.5228, 103.7444, 99.0968, 97.3803, 94.7183, 93.5469, 93.3558, 92.7683, 92.4518, 91.9137, 91.1002, 91.4344, 91.5447, 91.869, 91.4849, 89.5592, 89.4764];
user = [1997.819, 1506.694, 1039.53, 752.5731, 601.969, 455.5632, 367.9342, 299.195, 242.0453, 224.7757, 192.9946, 174.8571, 160.3457, 154.5173, 145.0055, 135.1156, 128.0744, 126.328, 119.6242, 118.4269];
avg = [211.0, 145.3, 119.5, 108.4, 100.7, 96.17, 94.27, 91.89, 90.81, 90.27, 89.32, 89.04, 88.11, 87.39, 87.0, 86.41, 86.0, 85.93, 84.56, 84.36];

mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

% legend('Location', 'Best', 'FontWeight', 'bold');
legend('Position', [0.73 0.77 0.1 0.1], 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([79.8, 170.2]); % Set the axis limits.
yticks(80:20:160); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/40_nonatt_test_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
