x = 0:10:200;
%lmy = [86.43, 86.38, 86.58, 86.47, 86.4, 86.5, 86.51, 86.54, 86.51, 86.62, 86.64, 86.72, 86.72, 86.58, 86.6, 86.71, 86.68, 86.61, 86.93, 86.93] / 100;
lmy = [86.66,86.58,86.73,86.86,86.83,86.81,86.90,86.82,86.83,86.75,86.79,86.86,86.91,86.94,86.97,86.94,86.89,87.01,87.00,86.97]/100;
lkrum = [86.09, 86.08, 86.04, 85.97, 85.88, 85.97, 86.02, 86.12, 86.14, 86.07, 86.12, 86.17, 86.16, 86.24, 86.19, 86.3, 86.2, 86.23, 86.17, 86.17] / 100;
luser = [11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35, 11.35];
lavg = [71.82, 72.17, 72.8, 72.39, 72.27, 73.33, 73.16, 73.58, 73.69, 73.46, 73.47, 73.48, 74.36, 74.52, 74.47, 74.5, 74.23, 74.07, 73.5, 73.5];
% my = [0.2723 0.6857 0.749 0.7922 0.8108 0.8174 0.8318 0.8403 0.8423 0.8441 0.851 0.8511 0.8549 0.8575 0.8578 0.8616 0.8626 0.8614 0.8646 0.8662 0.8693];
my = [29.23,69.09,76.42,79.20,80.64,82.12,83.20,83.67,84.06,84.50,84.86,85.30,85.63,85.80,85.83,86.14,86.28,86.41,86.66,86.79,86.97];
my = my/100;
krum = [0.351 0.6935 0.7526 0.7828 0.8007 0.8115 0.8185 0.8261 0.8325 0.8376 0.8434 0.8471 0.8463 0.852 0.8526 0.8579 0.8588 0.8598 0.8597 0.8607 0.8617];
user = [0.0818 0.0851 0.1027 0.1599 0.1272 0.1228 0.118 0.1139 0.1135 0.1139 0.1165 0.1154 0.1178 0.1159 0.1142 0.1136 0.1135 0.1135 0.1135 0.1135 0.1135];
avg = [0.2426 0.2119 0.297 0.4155 0.4746 0.5105 0.5524 0.5941 0.6239 0.6534 0.6634 0.665 0.6782 0.6922 0.6814 0.6786 0.6859 0.7068 0.7211 0.7346 0.735];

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

legend('Position', [0.72 0.33 0.1 0.1], 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([1, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.02, 0.93]); % Set the axis limits.
yticks(0.15:0.15:0.9); % Set the tick positions.

positionB = [0.606, 0.52, 0.28, 0.14]; % [left, bottom, width, height]
% Create figure B.
axesB = axes('Position', positionB);

% Draw the desired plot in figure B.
x2 = 181:1:200;
plot(axesB, x2, lmy, '-', 'Color', mc, 'LineWidth', 1.5);
hold on; % Keep the current plot to add more elements.
plot(axesB, x2, lkrum, '-.', 'Color', kc, 'LineWidth', 1.5);

xlim([180.5, 201]); % Set the axis limits.
xticks(180:5:201); % Set the tick positions.
ylim([0.857, 0.872]); % Set the axis limits.
yticks(0.85:0.01:0.87); % Set the tick positions.
set(gca, 'FontSize', 10, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
%exportgraphics(gcf, './image/80_satt_test_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
