x = 10:10:200;

%my = [186.5195, 125.0581, 103.3167, 94.1038, 90.2118, 88.0192, 86.6201, 84.5398, 83.57, 82.4877, 81.5904, 80.7273, 80.6752, 79.9323, 79.568, 79.1573, 78.5624, 78.3842, 77.6646, 77.639];
my = [182.64,128.66,107.83,97.93,93.04,89.85,87.50,85.86,84.68,83.44,82.71,82.32,81.47,80.72,80.13,79.91,79.53,78.79,78.41,78.09];
krum = [207.1912, 143.8723, 119.7931, 107.822, 100.8185, 96.4199, 93.2348, 91.0217, 89.265, 88.1651, 87.699, 86.927, 86.2871, 85.888, 85.3513, 85.2793, 84.8849, 84.3103, 83.9174, 83.5732];
user = [1983.021, 1462.706, 1021.425, 805.4191, 672.1241, 559.0994, 430.5402, 341.6318, 280.9719, 230.312, 207.1144, 198.9129, 185.9466, 176.1617, 162.2688, 153.3286, 143.1842, 134.2375, 129.8273, 125.8918];
avg = [206.7, 144.0, 119.8, 107.2, 100.0, 95.73, 92.27, 89.93, 88.43, 87.01, 86.23, 85.31, 84.59, 84.09, 83.34, 82.74, 82.27, 81.77, 81.42, 81.02];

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
ylim([73, 177.2]); % Set the axis limits.
yticks(80:20:160); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/80_nonatt_test_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
