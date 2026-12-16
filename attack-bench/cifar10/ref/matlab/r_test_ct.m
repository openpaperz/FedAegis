x = 10:10:200;
%lmy = [78.79, 78.58, 78.61, 78.67, 78.49, 78.3, 78.58, 78.46, 78.3, 78.33, 78.19, 78.06, 78.21, 78.14, 78.18, 78.48, 78.06, 77.98, 78.1, 78.13];
lmy = [77.62,77.61,77.63,77.53,77.53,77.43,77.41,77.43,77.46,77.43,77.42,77.45,77.53,77.50,77.54,77.42,77.28,77.31,77.38,77.27];
lkrum = [84.02, 83.8, 83.8, 83.65, 83.71, 83.71, 83.74, 83.89, 83.67, 83.61, 83.49, 83.46, 83.46, 83.32, 83.29, 83.3, 83.28, 83.39, 83.42, 83.7];
luser = [564.9, 590.3, 615.6, 623.9, 609.5, 593.6, 553.6, 604.6, 590.0, 591.7, 583.9, 572.4, 612.0, 570.1, 566.2, 569.7, 583.5, 555.0, 569.5, 582.5];
lavg = [176.6, 198.0, 202.9, 199.8, 186.9, 182.1, 161.5, 207.8, 184.7, 187.6, 176.2, 175.1, 210.2, 169.0, 178.5, 178.2, 191.9, 170.3, 192.9, 193.7];
% my = [189.6, 127.7, 105.5, 95.44, 91.15, 88.78, 87.12, 85.15, 83.92, 82.87, 81.64, 80.85, 80.63, 80.1, 80.0, 79.66, 78.99, 78.92, 78.33, 78.13];
my = [178.43,124.94,105.27,95.64,90.82,87.85,85.72,84.33,83.25,81.98,81.21,80.86,80.08,79.42,78.90,78.57,78.10,77.62,77.42,77.27];
krum = [208.5, 144.9, 121.2, 108.5, 101.5, 97.09, 93.25, 91.19, 89.49, 88.21, 87.6, 86.91, 85.98, 85.37, 84.81, 84.46, 84.29, 83.93, 83.61, 83.7];
user = [749.6, 647.7, 580.2, 645.2, 623.6, 567.0, 573.8, 562.0, 553.3, 574.1, 556.7, 585.1, 566.6, 638.3, 640.8, 659.0, 605.8, 593.8, 591.7, 582.5];
avg = [200.4, 209.1, 180.0, 224.7, 186.9, 173.2, 182.8, 170.9, 165.8, 202.6, 191.4, 207.6, 191.4, 194.8, 190.4, 211.5, 209.4, 196.9, 187.6, 193.7];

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
ylim([0, 899]); % Set the axis limits.
yticks(0:100:800); % Set the tick positions.

positionB = [0.606, 0.4, 0.28, 0.14]; % [left, bottom, width, height]
% Create figure B.
axesB = axes('Position', positionB);

% Draw the desired plot in figure B.
x2 = 181:1:200;
plot(axesB, x2, lmy, '-', 'Color', mc, 'LineWidth', 1.5);
hold on; % Keep the current plot to add more elements.
plot(axesB, x2, lkrum, '-.', 'Color', kc, 'LineWidth', 1.5);

xlim([180.5, 201]); % Set the axis limits.
xticks(180:5:201); % Set the tick positions.
ylim([74, 87]); % Set the axis limits.
yticks(75:5:89); % Set the tick positions.
set(gca, 'FontSize', 10, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
% exportgraphics(gcf, './image/80_ratt_test_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
