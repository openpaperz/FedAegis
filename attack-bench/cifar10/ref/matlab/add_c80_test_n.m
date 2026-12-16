x = 10:10:200;

%my = [186.5195, 125.0581, 103.3167, 94.1038, 90.2118, 88.0192, 86.6201, 84.5398, 83.57, 82.4877, 81.5904, 80.7273, 80.6752, 79.9323, 79.568, 79.1573, 78.5624, 78.3842, 77.6646, 77.639];
my = [182.64,128.66,107.83,97.93,93.04,89.85,87.50,85.86,84.68,83.44,82.71,82.32,81.47,80.72,80.13,79.91,79.53,78.79,78.41,78.09];
krum = [ 196.208,139.337,119.596,109.592,103.217,99.150,96.868,95.041,93.142,92.689,92.364,93.024,93.996,92.844,92.550,93.058,92.956,92.302,91.990,92.527 ];
user = [1983.021, 1462.706, 1021.425, 805.4191, 672.1241, 559.0994, 430.5402, 341.6318, 280.9719, 230.312, 207.1144, 198.9129, 185.9466, 176.1617, 162.2688, 153.3286, 143.1842, 134.2375, 129.8273, 125.8918];
avg = [ 196.204,140.423,118.263,106.451,99.835,96.084,92.839,90.701,89.549,88.302,87.803,87.142,86.576,86.448,85.496,84.625,84.129,83.965,83.380,83.240 ];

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

legend('Location', 'northwest', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([73, 199.2]); % Set the axis limits.
yticks(80:20:180); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/add_80_nonatt_test_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
