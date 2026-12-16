x = 10:10:200;
%lmy = [78.79, 78.58, 78.61, 78.67, 78.49, 78.3, 78.58, 78.46, 78.3, 78.33, 78.19, 78.06, 78.21, 78.14, 78.18, 78.48, 78.06, 77.98, 78.1, 78.1];
lmy = [77.67,77.75,77.49,77.59,77.47,77.36,77.24,77.37,77.38,77.50,77.48,77.39,77.39,77.31,77.31,77.41,77.27,77.25,77.12,77.02];
lkrum = [84.02, 83.8, 83.8, 83.65, 83.71, 83.71, 83.74, 83.89, 83.67, 83.61, 83.49, 83.46, 83.46, 83.32, 83.29, 83.3, 83.28, 83.39, 83.42, 83.78];
luser = [1146.0, 1136.0, 1044.0, 1006.0, 995.6, 1042.0, 1079.0, 1062.0, 1058.0, 1020.0, 942.4, 917.3, 912.7, 880.3, 935.0, 859.6, 918.8, 947.1, 955.6, 1013.0];
lavg = [117.4, 117.4, 117.3, 117.0, 116.4, 116.2, 115.7, 116.0, 116.1, 115.9, 115.3, 115.0, 115.6, 115.2, 115.0, 115.0, 115.5, 115.2, 115.4, 115.8];
%my = [189.6, 127.7, 105.5, 95.44, 91.15, 88.78, 87.12, 85.15, 83.92, 82.87, 81.64, 80.85, 80.63, 80.1, 80.0, 79.66, 78.99, 78.92, 78.33, 78.1];
my = [179.00,124.44,104.73,95.61,90.22,87.70,85.15,84.03,82.93,82.16,81.48,80.28,79.46,79.10,78.67,78.05,77.62,77.67,77.48,77.02];
krum = [208.5, 144.9, 121.2, 108.5, 101.5, 97.09, 93.25, 91.19, 89.49, 88.21, 87.6, 86.91, 85.98, 85.37, 84.81, 84.46, 84.29, 83.93, 83.61, 83.78];
user = [2736.0, 2360.0, 2801.0, 2539.0, 2604.0, 2298.0, 2302.0, 2076.0, 1884.0, 1914.0, 1739.0, 1714.0, 1763.0, 1542.0, 1583.0, 1346.0, 1083.0, 1159.0, 1020.0, 1013.0];
avg = [642.3, 383.6, 287.8, 249.0, 216.3, 194.1, 178.1, 165.2, 156.3, 148.9, 141.9, 136.5, 131.0, 126.7, 124.9, 122.2, 119.7, 118.3, 115.9, 115.8];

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

legend('Location', 'northeast', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Loss', 'FontWeight', 'bold');
xlim([0, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0, 2850]); % Set the axis limits.
yticks(0:500:2500); % Set the tick positions.

positionB = [0.606, 0.23, 0.28, 0.14]; % [left, bottom, width, height]
% Create figure B.
axesB = axes('Position', positionB);

% Draw the desired plot in figure B.
x2 = 181:1:200;
plot(axesB, x2, lmy, '-', 'Color', mc, 'LineWidth', 1.5);
hold on; % Keep the current plot to add more elements.
plot(axesB, x2, lkrum, '-.', 'Color', kc, 'LineWidth', 1.5);
plot(axesB, x2, lavg, '--', 'Color', ac, 'LineWidth', 1.5);

xlim([180.5, 201]); % Set the axis limits.
xticks(180:5:201); % Set the tick positions.
ylim([63, 137]); % Set the axis limits.
yticks(75:25:125); % Set the tick positions.
set(gca, 'FontSize', 10, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
% exportgraphics(gcf, './image/80_ratt_test_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
