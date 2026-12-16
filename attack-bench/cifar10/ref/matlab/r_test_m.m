x = 0:10:200;
%lmy = [86.5, 86.49, 86.38, 86.44, 86.42, 86.4, 86.55, 86.51, 86.64, 86.72, 86.66, 86.49, 86.61, 86.8, 86.71, 86.7, 86.57, 86.74, 86.81, 86.81] / 100;
lmy = [86.64,86.61,86.75,86.85,86.82,86.79,86.93,86.83,86.79,86.79,86.79,86.81,86.89,86.94,87.04,86.97,86.91,87.01,86.99,87.00]/100;
lkrum = [86.19, 86.25, 86.27, 86.28, 86.22, 86.18, 86.26, 86.24, 86.23, 86.22, 86.22, 86.27, 86.35, 86.35, 86.35, 86.29, 86.3, 86.31, 86.31, 86.31] / 100;
%my = [0.4659 0.6916 0.7592 0.7987 0.8198 0.8258 0.8303 0.8387 0.8449 0.8483 0.8499 0.8527 0.856 0.8605 0.8612 0.8629 0.8629 0.8651 0.8647 0.8672 0.8681];
my = [46.59, 68.03,76.13,79.05,80.57,82.11,83.14,83.64,84.04,84.54,84.87,85.26,85.62,85.74,85.85,86.12,86.23,86.39,86.64,86.79,87.00];
my = my/100;
krum = [0.2786 0.7071 0.7625 0.7878 0.8092 0.814 0.8231 0.831 0.8395 0.8442 0.8453 0.8492 0.8506 0.8554 0.8573 0.8583 0.8608 0.8612 0.8617 0.8622 0.8631];
user = [0.0873 0.1134 0.0796 0.0703 0.0655 0.0762 0.1055 0.0821 0.0935 0.1286 0.0835 0.1289 0.0605 0.1141 0.0929 0.0919 0.093 0.0808 0.1416 0.0796 0.0559];
avg = [0.1102 0.162 0.1036 0.1289 0.0735 0.1242 0.0926 0.1077 0.1462 0.1439 0.1465 0.2115 0.1252 0.122 0.1045 0.0904 0.1414 0.0787 0.1639 0.1061 0.1658];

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

legend('Location', 'east', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([1, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.02, 0.93]); % Set the axis limits.
yticks(0.15:0.15:0.9); % Set the tick positions.

positionB = [0.606, 0.67, 0.28, 0.14]; % [left, bottom, width, height]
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
% exportgraphics(gcf, './image/80_ratt_test_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
